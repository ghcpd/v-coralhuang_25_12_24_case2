"""Thread-safe user store that validates and provides snapshots."""
from threading import RLock
from .validation import validate_user
from .logging_utils import log_event
from .metrics import metrics
from .index import UserIndex


class UserStore:
    def __init__(self, users=None):
        self._lock = RLock()
        self._users = []
        self._index = None
        if users:
            self.load(users)

    def load(self, users):
        """Load and validate users. Repairs where possible."""
        valid = []
        for u in users:
            ok, repaired = validate_user(u)
            if ok:
                valid.append(repaired)
            else:
                log_event("validation_failed", user_id=(u.get("id") if isinstance(u, dict) else None), action="skipped")
        with self._lock:
            self._users = valid
            self._index = UserIndex(self._users)

    def snapshot(self):
        """Return a stable snapshot list of users for concurrent reads."""
        with self._lock:
            return list(self._users)

    def get_by_id(self, uid):
        with self._lock:
            return self._index.get(uid)

    def add(self, user):
        ok, repaired = validate_user(user)
        if not ok:
            return False
        with self._lock:
            self._users.append(repaired)
            self._index.add(repaired)
        return True

    def remove(self, uid):
        with self._lock:
            self._users = [u for u in self._users if u.get("id") != uid]
            self._index.remove(uid)
