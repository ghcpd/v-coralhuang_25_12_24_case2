import unittest
from user_display_optimized import display_users, filter_users
from user_display import metrics, logger

class ValidationTest(unittest.TestCase):
    def test_invalid_users_increment_metrics_and_log(self):
        users = [
            {"id": 1, "name": "Good", "email": "g@x.com", "last_login": "2025-01-01"},
            {"name": "BadNoId"},
            {"id": 3, "name": "BadTS", "email": "b@x.com", "last_login": "not-a-date"},
        ]
        logger.clear()
        metrics.set("invalid_users", 0)
        out = display_users(users, fmt="compact")
        self.assertIn("PROCESSED=2", out)
        snap = metrics.snapshot()
        self.assertGreaterEqual(snap["invalid_users"], 1)
        logs = logger.collected_logs
        self.assertTrue(any(l["error_type"] == "missing_id" or l["error_type"] == "invalid_timestamp" for l in logs))

if __name__ == "__main__":
    unittest.main()
