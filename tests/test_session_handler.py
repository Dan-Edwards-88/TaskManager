"""
Covers the admin bootstrap path and a normal logout.
We patch input/getpass and file methods to avoid disk and real prompts.
"""

import unittest
from unittest.mock import patch
from session_handler import Session


class TestSessionHandler(unittest.TestCase):
    """Login creates Admin when empty, then logs in as Admin; logout clears state."""

    @patch("session_handler.FH.write_text")
    @patch("session_handler.FH.read_lines")
    @patch("session_handler.getpass.getpass")
    @patch("builtins.input")
    def test_login_bootstraps_and_logs_in_admin(
        self, mock_input, mock_getpass, mock_read_lines, mock_write_text
    ):
        # first read: no users -> creates Admin, second read: has Admin
        mock_read_lines.side_effect = [
            [],
            ["Admin, admin"],
        ]
        # both input() prompts will just return "Admin"
        mock_input.return_value = "Admin"
        # both password prompts will return "admin"
        mock_getpass.return_value = "admin"

        s = Session()
        print("\n")
        level = s.login()

        # file should be written once with default admin pair
        mock_write_text.assert_called_once_with("Admin, admin")

        # session should reflect Admin login
        self.assertEqual(level, 1)
        self.assertEqual(s.user, "Admin")
        self.assertEqual(s.access_level, 1)

    def test_logout(self):
        s = Session()
        s.user = "Alice"
        s.access_level = 1
        print("\n")
        s.logout()
        self.assertIsNone(s.user)
        self.assertEqual(s.access_level, 2)


if __name__ == "__main__":
    unittest.main()
