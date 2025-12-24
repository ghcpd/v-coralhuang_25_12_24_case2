"""
Filters subpackage for user filtering.
Supports case-sensitive/insensitive and regex filters.
"""

from typing import List, Dict, Any, Callable
from abc import ABC, abstractmethod
import re
from ..metrics import get_metrics


class Filter(ABC):
    """Base filter interface."""

    @abstractmethod
    def matches(self, user: Dict[str, Any]) -> bool:
        """Check if user matches filter criteria."""
        pass


class FieldFilter(Filter):
    """Simple field equality or substring filter."""

    def __init__(
        self,
        field: str,
        value: Any,
        case_sensitive: bool = True,
        substring: bool = False,
    ):
        self.field = field
        self.value = value
        self.case_sensitive = case_sensitive
        self.substring = substring

    def matches(self, user: Dict[str, Any]) -> bool:
        """Check if user field matches."""
        user_value = user.get(self.field)
        if user_value is None:
            return False

        user_str = str(user_value)
        filter_str = str(self.value)

        if not self.case_sensitive:
            user_str = user_str.lower()
            filter_str = filter_str.lower()

        if self.substring:
            return filter_str in user_str
        else:
            return user_str == filter_str

        return False


class RegexFilter(Filter):
    """Regex pattern filter."""

    def __init__(self, field: str, pattern: str, flags: int = 0):
        self.field = field
        self.pattern = pattern
        self.regex = re.compile(pattern, flags)

    def matches(self, user: Dict[str, Any]) -> bool:
        """Check if user field matches regex."""
        user_value = user.get(self.field)
        if user_value is None:
            return False
        return self.regex.search(str(user_value)) is not None


class CompositeFilter(Filter):
    """Combine filters with AND/OR logic."""

    def __init__(self, filters: List[Filter], mode: str = "AND"):
        self.filters = filters
        self.mode = mode.upper()
        if self.mode not in ["AND", "OR"]:
            raise ValueError("mode must be 'AND' or 'OR'")

    def matches(self, user: Dict[str, Any]) -> bool:
        """Check if user matches all (AND) or any (OR) filter."""
        if not self.filters:
            return True

        if self.mode == "AND":
            return all(f.matches(user) for f in self.filters)
        else:  # OR
            return any(f.matches(user) for f in self.filters)


def apply_filters(
    users: List[Dict[str, Any]], filters: List[Filter]
) -> List[Dict[str, Any]]:
    """Apply filters to users list."""
    if not filters:
        return users

    metrics = get_metrics()
    result = []

    for user in users:
        if all(f.matches(user) for f in filters):
            result.append(user)
        else:
            metrics.record_filtered_user()

    return result
