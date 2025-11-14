import pytest
import os
import sys
from pathlib import Path

# Add parent directory to path to import database module
sys.path.insert(0, str(Path(__file__).parent.parent))

from database import Database


class TestAddTask:
    """Tests for adding tasks functionality."""
    
    @pytest.fixture
    def db(self):
        """Create an isolated test database."""
        test_db_path = "test_tasks.db"
        # Remove test database if it exists
        if os.path.exists(test_db_path):
            os.remove(test_db_path)
        
        db = Database(db_path=test_db_path)
        yield db
        
        # Cleanup
        if os.path.exists(test_db_path):
            os.remove(test_db_path)
    
    def test_add_task_success(self, db):
        """Test successfully adding a task."""
        task_id = db.add_task("Test task description")
        
        assert task_id is not None
        assert isinstance(task_id, int)
        assert task_id > 0
        
        # Verify task was added
        task = db.get_task(task_id)
        assert task is not None
        assert task[0] == task_id
        assert task[1] == "Test task description"
        assert task[2] == False  # Not completed
    
    def test_add_task_multiple_tasks(self, db):
        """Test adding multiple tasks."""
        task1_id = db.add_task("First task")
        task2_id = db.add_task("Second task")
        task3_id = db.add_task("Third task")
        
        assert task1_id != task2_id
        assert task2_id != task3_id
        
        # Verify all tasks exist
        tasks = db.get_all_tasks()
        assert len(tasks) == 3
    
    def test_add_task_empty_description(self, db):
        """Test adding a task with empty description (should still work, but may not be ideal)."""
        task_id = db.add_task("")
        
        assert task_id is not None
        task = db.get_task(task_id)
        assert task[1] == ""
    
    def test_add_task_special_characters(self, db):
        """Test adding a task with special characters."""
        description = "Task with special chars: !@#$%^&*()_+-=[]{}|;':\",./<>?"
        task_id = db.add_task(description)
        
        task = db.get_task(task_id)
        assert task[1] == description
    
    def test_add_task_long_description(self, db):
        """Test adding a task with a very long description."""
        long_description = "A" * 1000
        task_id = db.add_task(long_description)
        
        task = db.get_task(task_id)
        assert task[1] == long_description

