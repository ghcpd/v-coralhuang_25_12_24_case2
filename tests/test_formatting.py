import unittest
import json
from user_display_optimized import display_users

class FormattingTest(unittest.TestCase):
    def setUp(self):
        self.users = [
            {"id": 1, "name": "X", "email": "x@e.com", "role": "User", "status": "Active", "last_login": "2025-01-01"},
            {"id": None, "name": None, "email": None},
        ]

    def test_json_formatter(self):
        out = display_users(self.users, fmt="json")
        parsed = json.loads(out)
        self.assertIn("processed", parsed)

    def test_table_formatter_stable(self):
        out = display_users(self.users, fmt="table")
        self.assertIn("ID", out.splitlines()[0])

    def test_compact_handles_malformed(self):
        out = display_users(self.users, fmt="compact")
        self.assertIn("PROCESSED=1", out)

if __name__ == "__main__":
    unittest.main()
