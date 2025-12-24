"""Index for fast id lookup with a small LRU cache and metrics."""
from functools import lru_cache
from threading import RLock
from .logging_utils import log_event
from .metrics import metrics


class UserIndex:
    def __init__(self, users):
        self._lock = RLock()
        # Create mapping id -> user
        self._map = {u["id"]: u for u in users if isinstance(u, dict) and "id" in u}

    def snapshot_list(self):
        # Return a shallow copy list snapshot
        return list(self._map.values())

    @lru_cache(maxsize=4096)
    def _cached_lookup(self, uid):
        with self._lock:
            u = self._map.get(uid)
            if u is not None:
                metrics.incr("cache_hits")
            else:
                metrics.incr("cache_misses")
            return u

    def get(self, uid):
        return self._cached_lookup(uid)

    def add(self, user):
        with self._lock:
            self._map[user["id"]] = user
            # clear small portion of cache when adding
            self._cached_lookup.cache_clear()

    def remove(self, uid):
        with self._lock:
            self._map.pop(uid, None)
            self._cached_lookup.cache_clear()
