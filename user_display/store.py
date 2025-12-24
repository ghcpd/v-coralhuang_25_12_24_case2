"""Thread-safe user store with snapshot and fast id lookup + cache."""
import threading
from .index import build_id_index
from .metrics import Metrics
from .validation.core import validate_user
from .logging_utils import get_logger

logger = get_logger("user_display.store")
metrics = Metrics.get_instance()


class UserStore:
    def __init__(self, users: list[dict]):
        # keep original list but build fast index
        self._lock = threading.RLock()
        self._users = list(users)
        self._id_index = build_id_index(self._users)
        # simple cache for lookups
        self._cache = {}

    def snapshot(self):
        """Return a shallow copy (stable view) suitable for concurrent readers."""
        with self._lock:
            return tuple(self._users)

    def get_user_by_id(self, uid):
        # fast path: cache
        with self._lock:
            if uid in self._cache:
                metrics.incr("cache_hits")
                return self._cache[uid]
            metrics.incr("cache_misses")
            u = self._id_index.get(int(uid))
            if u is None:
                return None
            valid, repaired = validate_user(u)
            if not valid:
                logger.warning("corrupted_user_returned", extra={"id": uid, "action": "skip"})
                metrics.incr("invalid_users")
                return None
            # cache repaired view (immutable-ish shallow dict)
            self._cache[uid] = repaired
            return repaired

    def filter_snapshot(self, criteria, *, parallel=True):
        # operate on a stable snapshot
        snap = self.snapshot()
        # import lazily to avoid cycles
        from .filters.core import apply_criteria

        return apply_criteria(snap, criteria, parallel=parallel)

    def export_to_string(self, *, fmt="compact"):
        from .formatters import format_compact, format_table, format_json

        snap = self.snapshot()
        if fmt == "compact":
            return format_compact(snap, show_all=True)
        if fmt == "table":
            return format_table(snap, show_all=True)
        if fmt == "json":
            return format_json(snap, show_all=True)
        raise ValueError(fmt)


# lightweight cache so repeated operations on the same list object are cheap
import weakref
_store_cache = weakref.WeakValueDictionary()
_store_cache_lock = threading.Lock()


def get_store(users):
    """Return a UserStore for `users`. If `users` is already a UserStore, return it.
    Reuse an existing UserStore instance when the same list object is passed repeatedly
    (uses id(users) as the cache key) which makes repeated get-by-id calls fast
    without changing the public API.
    """
    if isinstance(users, UserStore):
        return users
    key = id(users)
    with _store_cache_lock:
        existing = _store_cache.get(key)
        if existing is not None:
            return existing
        s = UserStore(list(users))
        try:
            _store_cache[key] = s
        except Exception:
            # cache best-effort
            pass
        return s
