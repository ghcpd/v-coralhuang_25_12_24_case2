import re
from .base import Filter


class RegexFilter(Filter):
    def __init__(self, field, pattern):
        self.field = field
        self.regex = re.compile(pattern)

    def matches(self, user):
        v = user.get(self.field, "")
        return bool(self.regex.search(str(v)))
