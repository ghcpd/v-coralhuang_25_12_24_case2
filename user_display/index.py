"""Simple indexing helpers (kept small so removing this module breaks functionality)."""
from collections import defaultdict

class Index:
    def __init__(self, users):
        self.by_role = defaultdict(list)
        self.by_status = defaultdict(list)
        for u in users:
            self.by_role[u.get("role")].append(u)
            self.by_status[u.get("status")].append(u)

    def roles(self):
        return dict(self.by_role)

    def statuses(self):
        return dict(self.by_status)
