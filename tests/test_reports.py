"""
Checks that reports.build_reports writes two text blobs with the right totals.
Only looks at basic numbers. We patch write_text to avoid disk.
"""

import unittest
from unittest.mock import patch
from datetime import datetime, timedelta
from reports import build_reports


class FakeTask:
    """Tiny stand-in for a Task with the fields we need."""
    def __init__(self, username, completed, due_days_from_today):
        self.username = username
        self.completed = completed
        self._due = datetime.today() + timedelta(days=due_days_from_today)

    def is_overdue(self) -> bool:
        return self._due.date() < datetime.today().date() and self.completed.lower() != "yes"


class TestReports(unittest.TestCase):
    """Basic smoke test for build_reports."""

    @patch("reports.FH.write_text")
    def test_build_reports_writes_user_and_task_text(self, mock_write_text):
        # 3 tasks total: 1 completed, 2 incomplete; 1 overdue (Bob)
        tasks = [
            FakeTask("Alice", "yes", -1),   # complete
            FakeTask("Alice", "no",   3),   # incomplete
            FakeTask("Bob",   "no",  -2),   # incomplete + overdue
        ]

        build_reports(tasks)

        # should be called twice: user_overview + task_overview
        self.assertEqual(mock_write_text.call_count, 2)

        # get the two text payloads (each call has 1 positional arg: text)
        texts = [c.args[0] for c in mock_write_text.call_args_list]
        self.assertEqual(len(texts), 2)

        # identify which is which by content (keep it simple)
        user_txt = next(t for t in texts if "Alice," in t and "Bob," in t)
        task_txt = next(t for t in texts if "Alice," not in t and "Bob," not in t)

        # user text has one line per user
        user_lines = user_txt.splitlines()
        self.assertTrue(any(line.startswith("Alice,") for line in user_lines))
        self.assertTrue(any(line.startswith("Bob,")   for line in user_lines))

        # task text basic totals: total, completed, not_completed, overdue, %, %
        parts = [p.strip() for p in task_txt.split(",")]
        self.assertEqual(int(parts[0]), 3)  # total
        self.assertEqual(int(parts[1]), 1)  # completed
        self.assertEqual(int(parts[2]), 2)  # not completed
        self.assertEqual(int(parts[3]), 1)  # overdue


if __name__ == "__main__":
    unittest.main()
