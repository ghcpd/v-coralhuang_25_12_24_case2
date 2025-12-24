"""Simple metrics collector with snapshotting."""
from threading import RLock


class Metrics:
    def __init__(self):
        self._lock = RLock()
        self.cache_hits = 0
        self.cache_misses = 0
        self.invalid_users = 0
        self.filtered_users = 0
        self.filter_workers = 0

    def incr(self, name, n=1):
        with self._lock:
            setattr(self, name, getattr(self, name) + n)

    def snapshot(self):
        with self._lock:
            return {
                "cache_hits": self.cache_hits,
                "cache_misses": self.cache_misses,
                "invalid_users": self.invalid_users,
                "filtered_users": self.filtered_users,
                "filter_workers": self.filter_workers,
            }


metrics = Metrics()