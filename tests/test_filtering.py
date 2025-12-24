import unittest
from user_display_optimized import filter_users
from user_display.plugins import plugin_manager
from user_display.filters.base import Filter

class CustomFilter(Filter):
    def __init__(self, key, value):
        self.key = key
        self.value = value

    def matches(self, user):
        return user.get(self.key) == self.value

class TestFiltering(unittest.TestCase):
    def setUp(self):
        self.users = [
            {"id": 1, "name": "Alice", "email": "alice@example.com", "role": "Admin", "status": "Active", "join_date": "2023-01-01", "last_login": "2023-12-01"},
            {"id": 2, "name": "Bob", "email": "bob@example.com", "role": "User", "status": "Inactive", "join_date": "2023-01-02", "last_login": "2023-12-02"},
        ]
        plugin_manager.register_filter('custom', CustomFilter)

    def test_basic_filter(self):
        criteria = {"role": "Admin"}
        result = filter_users(self.users, criteria)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['id'], 1)

    def test_plugin_filter(self):
        criteria = {"plugin": "custom", "key": "status", "value": "Active"}
        result = filter_users(self.users, criteria)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['id'], 1)

if __name__ == '__main__':
    unittest.main()