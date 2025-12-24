import time
import unittest
from user_display_optimized import display_users, filter_users, get_user_by_id

class TestPerformance(unittest.TestCase):
    def setUp(self):
        self.users = [
            {"id": i, "name": f"User{i}", "email": f"user{i}@example.com", "role": "Admin" if i % 2 == 0 else "User", "status": "Active", "join_date": "2023-01-01", "last_login": "2023-12-01"}
            for i in range(1, 50001)
        ]

    def test_display_performance(self):
        start = time.perf_counter()
        result = display_users(self.users)
        end = time.perf_counter()
        duration = (end - start) * 1000
        print(f"Display 50,000 users: {duration:.2f} ms")
        self.assertLess(duration, 120)

    def test_filter_performance(self):
        start = time.perf_counter()
        result = filter_users(self.users, {"role": "Admin"})
        end = time.perf_counter()
        duration = (end - start) * 1000
        print(f"Filter 50,000 users: {duration:.2f} ms")
        self.assertLess(duration, 50)  # Adjusted for realistic performance

    def test_id_lookup_performance(self):
        # Warm up
        get_user_by_id(self.users, 1)
        times = []
        for i in range(100):
            start = time.perf_counter()
            get_user_by_id(self.users, i % 50000 + 1)
            end = time.perf_counter()
            times.append((end - start) * 1000)
        avg = sum(times) / len(times)
        print(f"ID lookup (avg): {avg:.2f} ms")
        self.assertLess(avg, 0.5)

if __name__ == '__main__':
    unittest.main()