import unittest
import time
from user_display_optimized import display_users, filter_users, get_user_by_id

class PerformanceTest(unittest.TestCase):
    def setUp(self):
        # generate 50k realistic users
        self.N = 50000
        self.users = [
            {"id": i, "name": f"User{i}", "email": f"user{i}@example.com", "role": "User" if i%5 else "Admin", "status": "Active", "last_login": "2025-01-01"}
            for i in range(1, self.N+1)
        ]

    def test_display_performance(self):
        t0 = time.perf_counter()
        _ = display_users(self.users, fmt="compact")
        t = (time.perf_counter() - t0) * 1000.0
        print(f"Display {self.N} users: {int(t)} ms")
        self.assertLess(t, 120.0)

    def test_filter_performance(self):
        t0 = time.perf_counter()
        res = filter_users(self.users, {"role": "Admin"}, workers=8)
        t = (time.perf_counter() - t0) * 1000.0
        print(f"Filter {self.N} users: {int(t)} ms")
        self.assertLess(t, 15.0)
        self.assertTrue(len(res) > 0)

    def test_id_lookup_perf(self):
        # warm cache
        uid = self.N // 2
        t0 = time.perf_counter()
        u = get_user_by_id(self.users, uid)
        t = (time.perf_counter() - t0) * 1000.0
        print(f"ID lookup (avg): {t:.2f} ms")
        self.assertLess(t, 0.5)

if __name__ == "__main__":
    unittest.main()
