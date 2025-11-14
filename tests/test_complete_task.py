import pytest
import os
import sys
from pathlib import Path

# Add parent directory to path to import database module
sys.path.insert(0, str(Path(__file__).parent.parent))

from database import Database


class TestCompleteTask:
    """Tests for completing tasks functionality."""
    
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
    
    def test_complete_task_success(self, db):
        """Test successfully completing an existing task."""
        task_id = db.add_task("Task to complete")
        
        # Verify task is not completed initially
        task = db.get_task(task_id)
        assert task[2] == False
        
        # Complete the task
        result = db.complete_task(task_id)
        
        assert result is True
        
        # Verify task is now completed
        task = db.get_task(task_id)
        assert task[2] == True
    
    def test_complete_task_not_found(self, db):
        """Test completing a non-existent task."""
        result = db.complete_task(999)
        
        assert result is False
    
    def test_complete_task_already_completed(self, db):
        """Test completing a task that is already completed."""
        task_id = db.add_task("Task to complete")
        db.complete_task(task_id)
        
        # Try to complete again
        result = db.complete_task(task_id)
        
        # Should still return True (task exists and is updated)
        assert result is True
        
        # Verify task is still completed
        task = db.get_task(task_id)
        assert task[2] == True
    
    def test_complete_task_multiple_tasks(self, db):
        """Test completing one task from multiple tasks."""
        task1_id = db.add_task("Task 1")
        task2_id = db.add_task("Task 2")
        task3_id = db.add_task("Task 3")
        
        # Complete task 2
        result = db.complete_task(task2_id)
        assert result is True
        
        # Verify only task 2 is completed
        assert db.get_task(task1_id)[2] == False
        assert db.get_task(task2_id)[2] == True
        assert db.get_task(task3_id)[2] == False
    
    def test_complete_task_zero_id(self, db):
        """Test completing with ID 0 (edge case)."""
        result = db.complete_task(0)
        assert result is False
    
    def test_complete_task_negative_id(self, db):
        """Test completing with negative ID (edge case)."""
        result = db.complete_task(-1)
        assert result is False
    
    def test_is_task_completed(self, db):
        """Test checking if a task is completed."""
        task_id = db.add_task("Task")
        
        # Initially not completed
        assert db.is_task_completed(task_id) == False
        
        # Complete the task
        db.complete_task(task_id)
        
        # Now should be completed
        assert db.is_task_completed(task_id) == True
    
    def test_is_task_completed_not_found(self, db):
        """Test checking completion status of non-existent task."""
        result = db.is_task_completed(999)
        assert result == False

