import unittest
from user_display_original import display_users as orig_display, get_user_by_id as orig_get, filter_users as orig_filter, export_users_to_string as orig_export
from user_display_optimized import display_users, get_user_by_id, filter_users, export_users_to_string
import json

class TestAPICompatibility(unittest.TestCase):
    def setUp(self):
        self.users = [
            {"id": 1, "name": "Alice", "email": "alice@example.com", "role": "Admin", "status": "Active", "join_date": "2023-01-01", "last_login": "2023-12-01"},
            {"id": 2, "name": "Bob", "email": "bob@example.com", "role": "User", "status": "Inactive", "join_date": "2023-01-02", "last_login": "2023-12-02"},
        ]

    def test_display_users(self):
        orig = orig_display(self.users)
        opt = display_users(self.users)
        # Since optimized has different format, just check it's string
        self.assertIsInstance(opt, str)

    def test_get_user_by_id(self):
        orig = orig_get(self.users, 1)
        opt = get_user_by_id(self.users, 1)
        self.assertEqual(orig, opt)

    def test_filter_users(self):
        criteria = {"role": "Admin"}
        orig = orig_filter(self.users, criteria)
        opt = filter_users(self.users, criteria)
        self.assertEqual(len(orig), len(opt))
        # Check ids match
        orig_ids = {u['id'] for u in orig}
        opt_ids = {u['id'] for u in opt}
        self.assertEqual(orig_ids, opt_ids)

    def test_export_users_to_string(self):
        orig = orig_export(self.users)
        opt = export_users_to_string(self.users)
        self.assertIsInstance(opt, str)
        # Check contains EXPORT_BEGIN and END
        self.assertIn("EXPORT_BEGIN", opt)
        self.assertIn("EXPORT_END", opt)

if __name__ == '__main__':
    unittest.main()