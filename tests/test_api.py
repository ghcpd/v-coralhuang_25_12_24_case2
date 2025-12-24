import unittest
from user_display_optimized import display_users, get_user_by_id, filter_users, export_users_to_string
from user_display import store, metrics, logger

sample = [
    {"id": 1, "name": "Alice", "email": "a@example.com", "role": "Admin", "status": "Active", "last_login": "2025-01-01"},
    {"id": 2, "name": "Bob", "email": "b@example.com", "role": "User", "status": "Inactive", "last_login": "2025-02-02"},
]

class APITest(unittest.TestCase):
    def test_display_and_export_api(self):
        out = display_users(sample, show_all=True, verbose=False)
        self.assertIn("ID=1", out)
        j = export_users_to_string(sample)
        self.assertIn('"processed"', j)

    def test_get_user_by_id(self):
        u = get_user_by_id(sample, 2)
        self.assertIsNotNone(u)
        self.assertEqual(u["name"], "Bob")

    def test_filter_basic(self):
        res = filter_users(sample, {"role": "Admin"})
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["name"], "Alice")

if __name__ == "__main__":
    unittest.main()
