import discord
from discord.ext import commands
import os
from dotenv import load_dotenv
from database import Database
import requests
import json
from typing import Optional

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
    
    def generate_image_with_fusion_brain(self, prompt: str) -> Optional[str]:
        """
        Generate an image using Fusion Brain API.
        Returns the image URL or None if generation fails.
        """
        if not self.fusion_brain_api_key or not self.fusion_brain_secret_key:
            return None
        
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
            
            return None
            
        except Exception as e:
            print(f"Error generating image: {e}")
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
    
    image_data = bot.generate_image_with_fusion_brain(prompt)
    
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

