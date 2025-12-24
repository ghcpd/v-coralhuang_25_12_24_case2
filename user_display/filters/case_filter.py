from .base import Filter


class CaseInsensitiveFilter(Filter):
    def __init__(self, field, substring):
        self.field = field
        self.substr = substring.lower()

    def matches(self, user):
        return self.substr in str(user.get(self.field, "")).lower()
