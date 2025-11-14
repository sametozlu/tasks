import pytest
import os
import sys
from pathlib import Path

# Add parent directory to path to import database module
sys.path.insert(0, str(Path(__file__).parent.parent))

from database import Database


class TestDeleteTask:
    """Tests for deleting tasks functionality."""
    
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
    
    def test_delete_task_success(self, db):
        """Test successfully deleting an existing task."""
        # Add a task first
        task_id = db.add_task("Task to delete")
        
        # Verify task exists
        assert db.get_task(task_id) is not None
        
        # Delete the task
        result = db.delete_task(task_id)
        
        assert result is True
        
        # Verify task is deleted
        assert db.get_task(task_id) is None
    
    def test_delete_task_not_found(self, db):
        """Test deleting a non-existent task."""
        result = db.delete_task(999)
        
        assert result is False
    
    def test_delete_task_multiple_tasks(self, db):
        """Test deleting one task from multiple tasks."""
        task1_id = db.add_task("Task 1")
        task2_id = db.add_task("Task 2")
        task3_id = db.add_task("Task 3")
        
        # Delete task 2
        result = db.delete_task(task2_id)
        assert result is True
        
        # Verify task 2 is deleted but others remain
        assert db.get_task(task1_id) is not None
        assert db.get_task(task2_id) is None
        assert db.get_task(task3_id) is not None
        
        # Verify total count
        tasks = db.get_all_tasks()
        assert len(tasks) == 2
    
    def test_delete_task_already_deleted(self, db):
        """Test deleting a task that was already deleted."""
        task_id = db.add_task("Task to delete")
        db.delete_task(task_id)
        
        # Try to delete again
        result = db.delete_task(task_id)
        assert result is False
    
    def test_delete_task_zero_id(self, db):
        """Test deleting with ID 0 (edge case)."""
        result = db.delete_task(0)
        assert result is False
    
    def test_delete_task_negative_id(self, db):
        """Test deleting with negative ID (edge case)."""
        result = db.delete_task(-1)
        assert result is False

