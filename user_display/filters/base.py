import re
from abc import ABC, abstractmethod

class Filter(ABC):
    @abstractmethod
    def matches(self, user):
        pass

class NameFilter(Filter):
    def __init__(self, name, case_sensitive=False, regex=False):
        self.name = name
        self.case_sensitive = case_sensitive
        self.regex = regex
        if regex:
            self.pattern = re.compile(name, 0 if case_sensitive else re.IGNORECASE)

    def matches(self, user):
        value = user.get('name', '')
        if not self.case_sensitive:
            value = value.lower()
            name = self.name.lower()
        if self.regex:
            return self.pattern.search(value)
        return name in value

class EmailFilter(Filter):
    def __init__(self, email, case_sensitive=True, regex=False):
        self.email = email
        self.case_sensitive = case_sensitive
        self.regex = regex
        if regex:
            self.pattern = re.compile(email, 0 if case_sensitive else re.IGNORECASE)

    def matches(self, user):
        value = user.get('email', '')
        if not self.case_sensitive:
            value = value.lower()
            email = self.email.lower()
        if self.regex:
            return self.pattern.search(value)
        return email in value

class RoleFilter(Filter):
    def __init__(self, role):
        self.role = role

    def matches(self, user):
        return user.get('role') == self.role

class StatusFilter(Filter):
    def __init__(self, status):
        self.status = status

    def matches(self, user):
        return user.get('status') == self.status

class CompositeFilter(Filter):
    def __init__(self, filters, operator='AND'):
        self.filters = filters
        self.operator = operator.upper()

    def matches(self, user):
        if self.operator == 'AND':
            return all(f.matches(user) for f in self.filters)
        elif self.operator == 'OR':
            return any(f.matches(user) for f in self.filters)
        return False