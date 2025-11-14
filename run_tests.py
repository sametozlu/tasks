"""
Script to run all pytest tests for the task manager bot.
"""
import pytest
import sys
import os

# Add the task_manager_bot directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == '__main__':
    # Run pytest with verbose output
    exit_code = pytest.main([__file__.replace('run_tests.py', 'tests'), '-v', '--tb=short'])
    sys.exit(exit_code)

