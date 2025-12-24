"""user_display package - exposes a high-performance, safe user display system.

Public conveniences:
- metrics: singleton metrics collector
- collected_logs: in-memory structured log list
- API functions are available through `user_display_optimized` for compatibility
"""
from . import logging_utils as _logging_utils
from . import metrics as _metrics

# expose inspectable handles for reviewers
metrics = _metrics.Metrics.get_instance()
collected_logs = _logging_utils.COLLECTED_LOGS

__all__ = [
    "metrics",
    "collected_logs",
]
