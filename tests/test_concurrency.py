import unittest
import threading
from user_display_optimized import filter_users

class ConcurrencyTest(unittest.TestCase):
    def test_parallel_filter_safe(self):
        users = [{"id": i, "name": f"User{i}", "email": f"u{i}@x.com", "role": "User"} for i in range(5000)]
        results = []
        def worker():
            res = filter_users(users, {"role": "User"}, workers=8)
            results.append(len(res))

        threads = [threading.Thread(target=worker) for _ in range(6)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertTrue(all(r == 5000 for r in results))

if __name__ == "__main__":
    unittest.main()
