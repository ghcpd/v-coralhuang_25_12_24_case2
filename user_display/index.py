"""
Index module for fast user lookups.
Provides O(1) ID lookups with LRU caching.
"""

from typing import Dict, Any, Optional
from threading import RLock
from collections import OrderedDict
from .metrics import get_metrics
from .logging_utils import get_logger


class LRUCache:
    """Thread-safe LRU cache for user lookups."""

    def __init__(self, max_size: int = 1000):
        self._cache: OrderedDict[Any, Dict[str, Any]] = OrderedDict()
        self._max_size = max_size
        self._lock = RLock()
        self._metrics = get_metrics()
        self._logger = get_logger()

    def get(self, key: Any) -> Optional[Dict[str, Any]]:
        """Get from cache, moving to end (most recent)."""
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
                self._metrics.record_cache_hit()
                self._logger.log("cache_hit", user_id=key)
                return self._cache[key].copy()
            else:
                self._metrics.record_cache_miss()
                return None

    def put(self, key: Any, value: Dict[str, Any]):
        """Put in cache, evicting oldest if necessary."""
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
            self._cache[key] = value.copy()
            if len(self._cache) > self._max_size:
                self._cache.popitem(last=False)

    def clear(self):
        """Clear cache."""
        with self._lock:
            self._cache.clear()


class UserIndex:
    """Fast user lookup by ID with caching."""

    def __init__(self, users: Dict[Any, Dict[str, Any]], cache_size: int = 1000):
        self._users = users  # Direct reference to user store
        self._cache = LRUCache(max_size=cache_size)
        self._lock = RLock()
        self._metrics = get_metrics()

    def get_by_id(self, user_id: Any) -> Optional[Dict[str, Any]]:
        """Get user by ID with caching."""
        # Check cache first
        cached = self._cache.get(user_id)
        if cached is not None:
            return cached

        # Look in main store
        with self._lock:
            for user in self._users:
                if user.get("id") == user_id:
                    self._cache.put(user_id, user)
                    return user.copy()

        return None

    def clear_cache(self):
        """Clear the cache."""
        self._cache.clear()

    def __repr__(self) -> str:
        return f"UserIndex(cache_size={self._cache._max_size})"
