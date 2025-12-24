import unittest
import threading
from user_display_optimized import filter_users
from user_display.metrics import metrics

class TestConcurrency(unittest.TestCase):
    def setUp(self):
        self.users = [
            {"id": i, "name": f"User{i}", "email": f"user{i}@example.com", "role": "Admin" if i % 2 == 0 else "User", "status": "Active", "join_date": "2023-01-01", "last_login": "2023-12-01"}
            for i in range(1, 101)
        ]

    def test_concurrent_filters(self):
        results = []
        def worker():
            res = filter_users(self.users, {"role": "Admin"})
            results.append(len(res))

        threads = [threading.Thread(target=worker) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # All should have same count
        expected = len([u for u in self.users if u['role'] == 'Admin'])
        for r in results:
            self.assertEqual(r, expected)

if __name__ == '__main__':
    unittest.main()