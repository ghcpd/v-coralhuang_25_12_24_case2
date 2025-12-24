"""
Metrics collection and reporting for user display operations.
Tracks performance, cache efficiency, and error recovery.
"""

from typing import Dict, Any
from threading import Lock
from dataclasses import dataclass, asdict


@dataclass
class Snapshot:
    """Immutable snapshot of current metrics."""
    cache_hits: int = 0
    cache_misses: int = 0
    invalid_users: int = 0
    filtered_users: int = 0
    parallel_workers: int = 1
    total_users_processed: int = 0
    validation_errors: int = 0
    recovery_count: int = 0


class MetricsCollector:
    """Thread-safe metrics collector."""

    def __init__(self):
        self._cache_hits = 0
        self._cache_misses = 0
        self._invalid_users = 0
        self._filtered_users = 0
        self._parallel_workers = 1
        self._total_users_processed = 0
        self._validation_errors = 0
        self._recovery_count = 0
        self._lock = Lock()

    def record_cache_hit(self, count: int = 1):
        """Record cache hit."""
        with self._lock:
            self._cache_hits += count

    def record_cache_miss(self, count: int = 1):
        """Record cache miss."""
        with self._lock:
            self._cache_misses += count

    def record_invalid_user(self, count: int = 1):
        """Record invalid user encountered."""
        with self._lock:
            self._invalid_users += count

    def record_filtered_user(self, count: int = 1):
        """Record user filtered out."""
        with self._lock:
            self._filtered_users += count

    def record_user_processed(self, count: int = 1):
        """Record user processed."""
        with self._lock:
            self._total_users_processed += count

    def record_validation_error(self, count: int = 1):
        """Record validation error."""
        with self._lock:
            self._validation_errors += count

    def record_recovery(self, count: int = 1):
        """Record recovery action."""
        with self._lock:
            self._recovery_count += count

    def set_parallel_workers(self, count: int):
        """Set number of parallel workers."""
        with self._lock:
            self._parallel_workers = count

    def snapshot(self) -> Snapshot:
        """Get immutable snapshot of current metrics."""
        with self._lock:
            return Snapshot(
                cache_hits=self._cache_hits,
                cache_misses=self._cache_misses,
                invalid_users=self._invalid_users,
                filtered_users=self._filtered_users,
                parallel_workers=self._parallel_workers,
                total_users_processed=self._total_users_processed,
                validation_errors=self._validation_errors,
                recovery_count=self._recovery_count,
            )

    def reset(self):
        """Reset all metrics."""
        with self._lock:
            self._cache_hits = 0
            self._cache_misses = 0
            self._invalid_users = 0
            self._filtered_users = 0
            self._validation_errors = 0
            self._recovery_count = 0

    def __repr__(self) -> str:
        s = self.snapshot()
        return (
            f"MetricsCollector("
            f"hits={s.cache_hits}, "
            f"misses={s.cache_misses}, "
            f"invalid={s.invalid_users}, "
            f"filtered={s.filtered_users})"
        )


# Global metrics instance
_global_metrics = MetricsCollector()


def get_metrics() -> MetricsCollector:
    """Get the global metrics collector."""
    return _global_metrics
