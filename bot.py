import discord
from discord.ext import commands
import os
from dotenv import load_dotenv
from database import Database
import requests
import json
from typing import Optional
import base64
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont

# Load environment variables from .env file
load_dotenv()


class TaskManagerBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix='!', intents=intents)
        self.db = Database()
        self.fusion_brain_api_key = os.getenv('FUSION_BRAIN_API_KEY', '')
        self.fusion_brain_secret_key = os.getenv('FUSION_BRAIN_SECRET_KEY', '')
    
    async def setup_hook(self):
        """Called when the bot is starting up."""
        pass
    
    async def on_ready(self):
        print(f'{self.user} has connected to Discord!')
    
    def generate_image_with_fusion_brain(self, prompt: str, description: str) -> Optional[str]:
        """
        Generate an image using Fusion Brain API.
        Returns the image URL or None if generation fails.
        """
        if not self.fusion_brain_api_key or not self.fusion_brain_secret_key:
            # Fallback to local generation if API keys are not provided
            return self.generate_local_celebration_image(description)
        
        try:
            # Fusion Brain API endpoint for image generation
            # Note: This is a placeholder - actual API endpoints may vary
            url = "https://api-key.fusionbrain.ai/key/api/v1/models"
            
            # Get available models
            headers = {
                "X-Key": f"Key {self.fusion_brain_api_key}",
                "X-Secret": f"Secret {self.fusion_brain_secret_key}"
            }
            
            response = requests.get(url, headers=headers)
            if response.status_code != 200:
                return None
            
            models = response.json()
            if not models:
                return None
            
            model_id = models[0].get('id')
            
            # Generate image
            generate_url = f"https://api-key.fusionbrain.ai/key/api/v1/text2image/run"
            generate_payload = {
                "type": "GENERATE",
                "numImages": 1,
                "width": 512,
                "height": 512,
                "generateParams": {
                    "query": prompt
                }
            }
            
            generate_response = requests.post(
                generate_url,
                headers=headers,
                json=generate_payload
            )
            
            if generate_response.status_code != 200:
                return None
            
            task_id = generate_response.json().get('uuid')
            
            # Check status and get image
            status_url = f"https://api-key.fusionbrain.ai/key/api/v1/text2image/status/{task_id}"
            
            import time
            for _ in range(30):  # Wait up to 30 seconds
                status_response = requests.get(status_url, headers=headers)
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    if status_data.get('status') == 'DONE':
                        images = status_data.get('images', [])
                        if images:
                            return images[0]  # Return base64 image or URL
                time.sleep(1)
            
            return self.generate_local_celebration_image(description)
            
        except Exception as e:
            print(f"Error generating image: {e}")
            return self.generate_local_celebration_image(description)

    def generate_local_celebration_image(self, description: str) -> Optional[str]:
        """
        Generate a simple celebratory badge locally using Pillow.
        Returns the image as a base64 string.
        """
        try:
            width, height = 800, 450
            background_color = "#1E1F2B"
            accent_color = "#FFB703"
            text_color = "#FFFFFF"
            secondary_color = "#8ECAE6"
            
            image = Image.new("RGB", (width, height), background_color)
            draw = ImageDraw.Draw(image)

            # Load fonts (fallback to default if truetype isn't available)
            font_candidates = [
                os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts", "arial.ttf"),
                os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Roboto-Bold.ttf"),
            ]
            font_path = next((path for path in font_candidates if os.path.exists(path)), None)
            
            title_font = ImageFont.truetype(font_path, 48) if font_path else ImageFont.load_default()
            subtitle_font = ImageFont.truetype(font_path, 32) if font_path else ImageFont.load_default()
            badge_font = ImageFont.truetype(font_path, 28) if font_path else ImageFont.load_default()
            
            # Title
            title_text = "🎉 Task Completed!"
            def measure(text: str, font: ImageFont.FreeTypeFont):
                bbox = draw.textbbox((0, 0), text, font=font)
                width = bbox[2] - bbox[0]
                height = bbox[3] - bbox[1]
                return width, height

            title_width, title_height = measure(title_text, title_font)
            draw.text(((width - title_width) / 2, 40), title_text, fill=accent_color, font=title_font)
            
            # Description (wrapped)
            max_chars = 32
            lines = []
            words = description.split()
            line = ""
            for word in words:
                if len(line + " " + word) <= max_chars:
                    line = f"{line} {word}".strip()
                else:
                    lines.append(line)
                    line = word
            if line:
                lines.append(line)
            
            current_y = 140
            for line in lines[:5]:  # limit lines
                text_width, text_height = measure(line, subtitle_font)
                draw.text(((width - text_width) / 2, current_y), line, fill=text_color, font=subtitle_font)
                current_y += text_height + 10
            
            # Badge
            badge_text = "Keep up the great work!"
            badge_width, badge_height = measure(badge_text, badge_font)
            badge_padding_x = 30
            badge_padding_y = 15
            badge_coords = [
                ((width - badge_width) / 2 - badge_padding_x, height - 150),
                ((width + badge_width) / 2 + badge_padding_x, height - 150 + badge_height + badge_padding_y * 2)
            ]
            draw.rounded_rectangle(badge_coords, radius=25, fill=secondary_color)
            draw.text(
                ((width - badge_width) / 2, height - 150 + badge_padding_y),
                badge_text,
                fill=background_color,
                font=badge_font
            )
            
            buffer = BytesIO()
            image.save(buffer, format="PNG")
            buffer.seek(0)
            return base64.b64encode(buffer.read()).decode("utf-8")
        except Exception as e:
            print(f"Error generating local image: {e}")
            return None


# Create bot instance
bot = TaskManagerBot()


@bot.command(name='add_task')
async def add_task(ctx, *, description: str):
    """Add a new task with the given description."""
    if not description:
        await ctx.send("Please provide a task description. Usage: !add_task <description>")
        return
    
    task_id = bot.db.add_task(description)
    await ctx.send(f"Task added! To list all tasks use !show_tasks")


@bot.command(name='delete_task')
async def delete_task(ctx, task_id: int):
    """Delete a task by its ID."""
    if bot.db.delete_task(task_id):
        await ctx.send(f"Task {task_id} deleted.")
    else:
        await ctx.send(f"Task {task_id} not found.")


@bot.command(name='show_tasks')
async def show_tasks(ctx):
    """Show all tasks."""
    tasks = bot.db.get_all_tasks()
    
    if not tasks:
        await ctx.send("You have no tasks.")
        return
    
    task_list = []
    for task_id, description, completed in tasks:
        status_icon = "✅" if completed else "☒"
        task_list.append(f"{task_id}: {description} (Completed: {status_icon})")
    
    # Format message - if single task, show on same line as header (like in images)
    if len(task_list) == 1:
        message = f"Here is the list of tasks. {task_list[0]}"
    else:
        message = "Here is the list of tasks.\n" + "\n".join(task_list)
    await ctx.send(message)


@bot.command(name='complete_task')
async def complete_task(ctx, task_id: int):
    """Mark a task as completed."""
    if bot.db.complete_task(task_id):
        await ctx.send(f"Task {task_id} marked as completed.")
    else:
        await ctx.send(f"Task {task_id} not found.")


@bot.command(name='celebrate')
async def celebrate(ctx, task_id: int):
    """Generate a celebration image for a completed task."""
    task = bot.db.get_task(task_id)
    
    if not task:
        await ctx.send(f"Task {task_id} not found.")
        return
    
    task_id_db, description, completed = task
    
    if not completed:
        await ctx.send(f"Task {task_id} is not completed yet. Please complete it first using !complete_task {task_id}")
        return
    
    # Generate celebration image
    prompt = f"A celebration poster or badge for completing the task: {description}. Colorful, festive design with congratulations message."
    
    image_data = bot.generate_image_with_fusion_brain(prompt, description)
    
    if image_data:
        # Save image locally
        import base64
        import os
        from datetime import datetime
        
        # Get the directory where bot.py is located
        bot_dir = os.path.dirname(os.path.abspath(__file__))
        images_dir = os.path.join(bot_dir, "images")
        os.makedirs(images_dir, exist_ok=True)
        
        image_filename = f"celebration_{task_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        image_path = os.path.join(images_dir, image_filename)
        
        # Decode base64 if needed
        try:
            image_bytes = base64.b64decode(image_data)
            with open(image_path, 'wb') as f:
                f.write(image_bytes)
            
            # Send image to Discord
            with open(image_path, 'rb') as f:
                picture = discord.File(f, filename=image_filename)
                await ctx.send(f"🎉 Congratulations on completing task {task_id}: {description}!", file=picture)
        except Exception as e:
            print(f"Error saving image: {e}")
            await ctx.send(f"🎉 Congratulations on completing task {task_id}: {description}!")
    else:
        # If image generation fails, send a text celebration message
        await ctx.send(f"🎉 Congratulations on completing task {task_id}: {description}! 🎊✨")


if __name__ == '__main__':
    # Get Discord bot token from environment variable
    token = os.getenv('DISCORD_BOT_TOKEN')
    if not token:
        print("Error: DISCORD_BOT_TOKEN environment variable is not set!")
        print("Please set it using: export DISCORD_BOT_TOKEN='your_token_here'")
    else:
        bot.run(token)

