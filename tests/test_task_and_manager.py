"""
Covers Task.is_overdue and TaskManager._save_all.
Mocks file writes so no files are needed.
"""

import unittest
from unittest.mock import patch
from datetime import datetime, timedelta

from session_handler import Session
from task_manager import Task, TaskManager


class TestTaskAndManager(unittest.TestCase):
    """Simple behaviour checks for Task and TaskManager."""

    def test_task_is_overdue_logic(self):
        added = datetime.today()
        past_due = datetime.today() - timedelta(days=2)
        future_due = datetime.today() + timedelta(days=2)

        t1 = Task(1, "Alice", "T1", "Desc", added, past_due, "no")   # overdue
        t2 = Task(2, "Bob",   "T2", "Desc", added, past_due, "yes")  # completed
        t3 = Task(3, "C",     "T3", "Desc", added, future_due, "no") # not due

        self.assertTrue(t1.is_overdue())
        self.assertFalse(t2.is_overdue())
        self.assertFalse(t3.is_overdue())

    @patch("task_manager.FH.write_lines")
    def test_save_all_serialises_expected_format(self, mock_write_lines):
        # prepare two tasks and check the lines passed to write_lines
        s = Session()
        tm = TaskManager(s)
        added = datetime.strptime("01 Jan 2025", "%d %b %Y")
        due   = datetime.strptime("10 Jan 2025", "%d %b %Y")

        t1 = Task(1, "Alice", "Title, With Comma", "Body, too", added, due, "no")
        t2 = Task(2, "Bob",   "Plain",             "Text",      added, due, "yes")
        tm._tasks = [t1, t2]

        tm._save_all()

        expected = [
            "Alice, Title,_ With Comma, Body,_ too, 10 Jan 2025, 01 Jan 2025, no",
            "Bob, Plain, Text, 10 Jan 2025, 01 Jan 2025, yes",
        ]
        mock_write_lines.assert_called_once_with(expected)


if __name__ == "__main__":
    unittest.main()
