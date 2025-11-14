import pytest
import os
import sys
from pathlib import Path

# Add parent directory to path to import database module
sys.path.insert(0, str(Path(__file__).parent.parent))

from database import Database


class TestShowTasks:
    """Tests for listing/showing tasks functionality."""
    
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
    
    def test_show_tasks_empty(self, db):
        """Test showing tasks when database is empty."""
        tasks = db.get_all_tasks()
        
        assert tasks == []
        assert len(tasks) == 0
    
    def test_show_tasks_single_task(self, db):
        """Test showing a single task."""
        task_id = db.add_task("Single task")
        tasks = db.get_all_tasks()
        
        assert len(tasks) == 1
        assert tasks[0][0] == task_id
        assert tasks[0][1] == "Single task"
        assert tasks[0][2] == False  # Not completed
    
    def test_show_tasks_multiple_tasks(self, db):
        """Test showing multiple tasks."""
        task1_id = db.add_task("Task 1")
        task2_id = db.add_task("Task 2")
        task3_id = db.add_task("Task 3")
        
        tasks = db.get_all_tasks()
        
        assert len(tasks) == 3
        assert tasks[0][0] == task1_id
        assert tasks[1][0] == task2_id
        assert tasks[2][0] == task3_id
    
    def test_show_tasks_ordered_by_id(self, db):
        """Test that tasks are ordered by ID."""
        # Add tasks in non-sequential order
        task2_id = db.add_task("Task 2")
        task1_id = db.add_task("Task 1")
        task3_id = db.add_task("Task 3")
        
        tasks = db.get_all_tasks()
        
        # Tasks should be ordered by ID
        assert tasks[0][0] < tasks[1][0]
        assert tasks[1][0] < tasks[2][0]
    
    def test_show_tasks_with_completed_status(self, db):
        """Test showing tasks with completed status."""
        task1_id = db.add_task("Incomplete task")
        task2_id = db.add_task("Complete task")
        
        # Mark second task as completed
        db.complete_task(task2_id)
        
        tasks = db.get_all_tasks()
        
        assert len(tasks) == 2
        assert tasks[0][2] == False  # First task not completed
        assert tasks[1][2] == True   # Second task completed
    
    def test_show_tasks_after_deletion(self, db):
        """Test showing tasks after some are deleted."""
        task1_id = db.add_task("Task 1")
        task2_id = db.add_task("Task 2")
        task3_id = db.add_task("Task 3")
        
        # Delete task 2
        db.delete_task(task2_id)
        
        tasks = db.get_all_tasks()
        
        assert len(tasks) == 2
        assert tasks[0][0] == task1_id
        assert tasks[1][0] == task3_id
    
    def test_show_tasks_all_completed(self, db):
        """Test showing all completed tasks."""
        task1_id = db.add_task("Task 1")
        task2_id = db.add_task("Task 2")
        
        db.complete_task(task1_id)
        db.complete_task(task2_id)
        
        tasks = db.get_all_tasks()
        
        assert len(tasks) == 2
        assert all(task[2] == True for task in tasks)  # All completed

