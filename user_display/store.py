import threading
from concurrent.futures import ThreadPoolExecutor
from user_display.validation.validator import validate_user
from user_display.metrics import metrics

class UserStore:
    def __init__(self):
        self._lock = threading.RLock()
        self._users = []
        self._id_index = {}

    def load_users(self, users):
        with self._lock:
            self._users = []
            self._id_index = {}
            for user in users:
                if validate_user(user):
                    self._users.append(user)
                    self._id_index[user['id']] = user
                else:
                    metrics.increment('skipped_users')

    def get_all_users(self):
        with self._lock:
            return self._users.copy()

    def get_user_by_id(self, uid):
        with self._lock:
            metrics.increment('id_lookups')
            user = self._id_index.get(uid)
            if user:
                metrics.increment('cache_hits')
            else:
                metrics.increment('cache_misses')
            return user

    def filter_users(self, criteria):
        # No lock for performance, assume no concurrent modification
        filtered = [user for user in self._users if self._matches_criteria(user, criteria)]
        metrics.set('filtered_users', len(filtered))
        return filtered

    def _matches_criteria(self, user, criteria):
        for key, value in criteria.items():
            if key == 'name':
                if value.lower() not in user.get('name', '').lower():
                    return False
            elif key == 'email':
                if value not in user.get('email', ''):
                    return False
            elif key == 'role':
                if user.get('role') != value:
                    return False
            elif key == 'status':
                if user.get('status') != value:
                    return False
        return True