import sqlite3
import os
from typing import List, Tuple, Optional


class Database:
    def __init__(self, db_path: str = "tasks.db"):
        """Initialize database connection and create tables if they don't exist."""
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Get a database connection."""
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Create tasks table if it doesn't exist."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                completed INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()
    
    def add_task(self, description: str) -> int:
        """Add a new task and return its ID."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO tasks (description) VALUES (?)", (description,))
        task_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return task_id
    
    def delete_task(self, task_id: int) -> bool:
        """Delete a task by ID. Returns True if task was deleted, False if not found."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted
    
    def get_all_tasks(self) -> List[Tuple[int, str, bool]]:
        """Get all tasks. Returns list of tuples: (id, description, completed)."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, description, completed FROM tasks ORDER BY id")
        tasks = [(row[0], row[1], bool(row[2])) for row in cursor.fetchall()]
        conn.close()
        return tasks
    
    def get_task(self, task_id: int) -> Optional[Tuple[int, str, bool]]:
        """Get a task by ID. Returns (id, description, completed) or None if not found."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, description, completed FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return (row[0], row[1], bool(row[2]))
        return None
    
    def complete_task(self, task_id: int) -> bool:
        """Mark a task as completed. Returns True if task was updated, False if not found."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE tasks SET completed = 1 WHERE id = ?", (task_id,))
        updated = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return updated
    
    def is_task_completed(self, task_id: int) -> bool:
        """Check if a task is completed. Returns True if completed, False otherwise."""
        task = self.get_task(task_id)
        if task:
            return task[2]  # completed status
        return False
    
    def clear_all_tasks(self):
        """Clear all tasks from the database (useful for testing)."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks")
        conn.commit()
        conn.close()

