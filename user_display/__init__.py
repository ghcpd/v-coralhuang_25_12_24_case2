"""User display package: exposes store, formatters, filters, plugins, metrics and logging utilities."""
from .store import UserStore
from .index import UserIndex
from .plugins import register_filter, unregister_filter, get_filters
from .formatters import format_compact, format_table, format_json
from .metrics import metrics
from .logging_utils import collected_logs, log_event

__all__ = ["UserStore", "UserIndex", "register_filter", "unregister_filter", "get_filters", "format_compact", "format_table", "format_json", "metrics", "collected_logs", "log_event"]