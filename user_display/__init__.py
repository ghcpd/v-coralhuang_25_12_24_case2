"""
User display module package.
High-performance, thread-safe user management system.
"""

from .store import UserStore
from .index import UserIndex
from .logging_utils import get_logger
from .metrics import get_metrics
from .formatters import get_formatter, register_formatter, list_formatters
from .filters import (
    Filter,
    FieldFilter,
    RegexFilter,
    CompositeFilter,
    apply_filters,
)
from .plugins import (
    register_filter_plugin,
    get_filter_plugin,
    list_filter_plugins,
)
from .validation import validate_user, repair_user, ensure_valid_user
from .errors import (
    UserDisplayError,
    ValidationError,
    CorruptedUserError,
    FilterError,
    FormatterError,
)

__all__ = [
    "UserStore",
    "UserIndex",
    "get_logger",
    "get_metrics",
    "get_formatter",
    "register_formatter",
    "list_formatters",
    "Filter",
    "FieldFilter",
    "RegexFilter",
    "CompositeFilter",
    "apply_filters",
    "register_filter_plugin",
    "get_filter_plugin",
    "list_filter_plugins",
    "validate_user",
    "repair_user",
    "ensure_valid_user",
    "UserDisplayError",
    "ValidationError",
    "CorruptedUserError",
    "FilterError",
    "FormatterError",
]
