import threading
from copy import deepcopy
from .metrics import metrics
from .logging_utils import logger

class Store:
    """In-memory store optimized for fast id lookup and snapshot reads."""
    def __init__(self, users=None):
        self._lock = threading.RLock()
        self._users = []
        self._by_id = {}
        if users:
            self.load(users)

    def load(self, users):
        # atomic replace
        with self._lock:
            self._users = list(users)
            self._by_id = {u.get("id"): u for u in self._users if u.get("id") is not None}

    def snapshot(self):
        # return an immutable shallow copy suitable for concurrent reads
        with self._lock:
            return tuple(self._users)

    def all_users(self):
        with self._lock:
            return list(self._users)

    def get_by_id(self, uid):
        with self._lock:
            u = self._by_id.get(uid)
            if u is not None:
                metrics.incr("cache_hits")
                return u
            metrics.incr("cache_misses")
            return None

    def add_or_update(self, user):
        with self._lock:
            uid = user.get("id")
            if uid in self._by_id:
                # replace in list
                for i, existing in enumerate(self._users):
                    if existing.get("id") == uid:
                        self._users[i] = user
                        break
            else:
                self._users.append(user)
            self._by_id[uid] = user


# module-level store instance used by optimized API
store = Store()
