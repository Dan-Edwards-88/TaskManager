"""
Basic tests for small helper functions.
Keeps it simple and only checks common cases.
"""

import unittest
from datetime import datetime, timedelta
from utilities import parse_title, parse_int, parse_date


class TestUtilities(unittest.TestCase):
    """Tests for title, int and date parsing."""

    def test_parse_title_normalises_and_validates(self):
        # trims and title-cases
        self.assertEqual(parse_title("  hello world "), "Hello World")
        # min length enforced
        with self.assertRaises(ValueError):
            parse_title("hi", min_length=3)

    def test_parse_title_allowed_disallowed(self):
        # allowed list
        with self.assertRaises(ValueError):
            parse_title("charlie", allowed_values=["Alice", "Bob"])
        self.assertEqual(parse_title("alice", allowed_values=["Alice"]), "Alice")
        # disallowed list
        with self.assertRaises(ValueError):
            parse_title("Alice", disallowed_values=["Alice"])

    def test_parse_title_allow_blank(self):
        self.assertIsNone(parse_title("   ", allow_blank=True))

    def test_parse_int_basic(self):
        self.assertEqual(parse_int("42"), 42)
        with self.assertRaises(ValueError):
            parse_int("not a number")
        with self.assertRaises(ValueError):
            parse_int("-1", min_value=0)

    def test_parse_date_future_only(self):
        tomorrow = (datetime.today() + timedelta(days=1)).strftime("%d %b %Y")
        self.assertEqual(parse_date(tomorrow), tomorrow)
        # yesterday rejected
        yesterday = (datetime.today() - timedelta(days=1)).strftime("%d %b %Y")
        with self.assertRaises(ValueError):
            parse_date(yesterday)


if __name__ == "__main__":
    unittest.main()
