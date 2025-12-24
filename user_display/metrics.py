import threading

class Metrics:
    def __init__(self):
        self._lock = threading.Lock()
        self.counters = {
            "cache_hits": 0,
            "cache_misses": 0,
            "invalid_users": 0,
            "filtered_users": 0,
            "filter_workers": 0,
        }

    def incr(self, name, amount=1):
        with self._lock:
            self.counters[name] = self.counters.get(name, 0) + amount

    def set(self, name, value):
        with self._lock:
            self.counters[name] = value

    def snapshot(self):
        with self._lock:
            return dict(self.counters)

metrics = Metrics()
