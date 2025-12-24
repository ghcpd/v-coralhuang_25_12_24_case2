import unittest
from user_display_optimized import display_users
import json

class TestFormatting(unittest.TestCase):
    def setUp(self):
        self.users = [
            {"id": 1, "name": "Alice", "email": "alice@example.com", "role": "Admin", "status": "Active", "join_date": "2023-01-01", "last_login": "2023-12-01"},
        ]

    def test_compact_format(self):
        result = display_users(self.users, format='compact')
        self.assertIn("ID=1", result)
        self.assertIn("NAME=Alice", result)

    def test_table_format(self):
        result = display_users(self.users, format='table')
        self.assertIn("ID | Name", result)
        self.assertIn("1 | Alice", result)

    def test_json_format(self):
        result = display_users(self.users, format='json')
        data = json.loads(result)
        self.assertIn('users', data)
        self.assertEqual(len(data['users']), 1)
        self.assertEqual(data['users'][0]['name'], 'Alice')

if __name__ == '__main__':
    unittest.main()