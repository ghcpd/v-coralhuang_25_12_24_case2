import unittest
from user_display_optimized import display_users
from user_display.metrics import metrics

class TestValidation(unittest.TestCase):
    def setUp(self):
        self.valid_users = [
            {"id": 1, "name": "Alice", "email": "alice@example.com", "role": "Admin", "status": "Active", "join_date": "2023-01-01", "last_login": "2023-12-01"},
        ]
        self.invalid_users = [
            {"id": 2, "name": "Bob"},  # missing fields
        ]

    def test_invalid_user_skipped(self):
        result = display_users(self.valid_users + self.invalid_users)
        # Should only show valid user
        self.assertIn("ID=1", result)
        self.assertNotIn("ID=2", result)
        # Metrics should have invalid_users
        snap = metrics.snapshot()
        self.assertGreater(snap.get('invalid_users', 0), 0)

if __name__ == '__main__':
    unittest.main()