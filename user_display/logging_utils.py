"""
Structured logging utilities for user display module.
Provides hierarchical, context-aware logging with automatic aggregation.
"""

from typing import Dict, List, Any
from datetime import datetime, timezone
from threading import Lock


class StructuredLogger:
    """Thread-safe structured logger for user display operations."""

    def __init__(self):
        self._logs: List[Dict[str, Any]] = []
        self._lock = Lock()

    def log(
        self,
        error_type: str,
        user_id: Any = None,
        recovery_action: str = None,
        details: Dict[str, Any] = None,
    ):
        """
        Log a structured event.

        Args:
            error_type: Type of error or event (e.g., "validation_failure", "recovery", "cache_hit")
            user_id: Affected user ID if applicable
            recovery_action: Action taken to recover from error
            details: Additional context
        """
        with self._lock:
            entry = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "error_type": error_type,
                "user_id": user_id,
                "recovery_action": recovery_action,
                "details": details or {},
            }
            self._logs.append(entry)

    def get_logs(self) -> List[Dict[str, Any]]:
        """Get all logged events."""
        with self._lock:
            return [log.copy() for log in self._logs]

    def clear(self):
        """Clear all logs."""
        with self._lock:
            self._logs.clear()

    def __repr__(self) -> str:
        logs = self.get_logs()
        if not logs:
            return "StructuredLogger(logs=[])"
        return f"StructuredLogger(logs={len(logs)} entries)"


# Global logger instance
_global_logger = StructuredLogger()


def get_logger() -> StructuredLogger:
    """Get the global logger instance."""
    return _global_logger
