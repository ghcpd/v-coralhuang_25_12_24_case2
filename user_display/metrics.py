"""Simple thread-safe metrics collector with snapshot() for tests."""
import threading
from dataclasses import dataclass, asdict


@dataclass
class MetricsSnapshot:
    cache_hits: int = 0
    cache_misses: int = 0
    invalid_users: int = 0
    filtered_users: int = 0
    parallel_filter_workers: int = 0


class Metrics:
    _instance = None
    _lock = threading.Lock()

    def __init__(self):
        self._lock = threading.Lock()
        self._counters = {
            "cache_hits": 0,
            "cache_misses": 0,
            "invalid_users": 0,
            "filtered_users": 0,
            "parallel_filter_workers": 0,
        }

    @classmethod
    def get_instance(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = Metrics()
            return cls._instance

    def incr(self, name: str, n: int = 1):
        with self._lock:
            if name not in self._counters:
                raise KeyError(name)
            self._counters[name] += n

    def snapshot(self) -> MetricsSnapshot:
        with self._lock:
            return MetricsSnapshot(**self._counters)

    def reset(self):
        with self._lock:
            for k in self._counters:
                self._counters[k] = 0

    def __repr__(self):
        return f"Metrics({self.snapshot()})"
