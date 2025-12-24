import unittest
from user_display_optimized import filter_users
from user_display import plugins

class FilteringTest(unittest.TestCase):
    def test_plugin_filter(self):
        users = [
            {"id": 1, "name": "A", "email": "a@x.com", "role": "User"},
            {"id": 2, "name": "B", "email": "b@x.com", "role": "Admin"},
        ]

        def is_admin(u):
            return u.get("role") == "Admin"

        plugins.register_filter("is_admin", is_admin)
        res = filter_users(users, {}, plugin="is_admin")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["id"], 2)

if __name__ == "__main__":
    unittest.main()
