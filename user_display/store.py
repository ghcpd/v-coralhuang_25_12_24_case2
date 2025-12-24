"""
Store module for managing user collections.
Provides thread-safe access to users with validation.
"""

from typing import List, Dict, Any, Optional
from threading import RLock
from .validation import ensure_valid_user
from .metrics import get_metrics


class UserStore:
    """Thread-safe user storage with automatic validation."""

    def __init__(self, users: List[Dict[str, Any]] = None):
        self._users: List[Dict[str, Any]] = []
        self._lock = RLock()
        self._metrics = get_metrics()

        if users:
            for user in users:
                self.add_user(user)

    def add_user(self, user: Dict[str, Any]) -> bool:
        """
        Add a user to the store.

        Returns:
            True if user was added (valid), False if skipped (invalid).
        """
        valid_user = ensure_valid_user(user)
        if valid_user is None:
            return False

        with self._lock:
            self._users.append(valid_user)
            self._metrics.record_user_processed()

        return True

    def get_all_users(self) -> List[Dict[str, Any]]:
        """Get a snapshot of all users."""
        with self._lock:
            return [user.copy() for user in self._users]

    def get_user_count(self) -> int:
        """Get total user count."""
        with self._lock:
            return len(self._users)

    def get_users_by_ids(self, ids: List[Any]) -> List[Dict[str, Any]]:
        """Get users by a list of IDs."""
        with self._lock:
            return [user.copy() for user in self._users if user.get("id") in ids]

    def __repr__(self) -> str:
        return f"UserStore(users={self.get_user_count()})"
