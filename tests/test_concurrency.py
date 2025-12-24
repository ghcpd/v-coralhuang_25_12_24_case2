"""
Test concurrency safety and consistent results.
Ensures thread-safe operations without data corruption.
"""

import pytest
import threading
import time
from user_display_optimized import (
    display_users,
    get_user_by_id,
    filter_users,
    export_users_to_string,
    sample_users,
)
from user_display import get_metrics


def test_concurrent_reads_display():
    """Test concurrent display_users calls."""
    users = sample_users[:100]
    results = []
    errors = []

    def display_thread():
        try:
            result = display_users(users, show_all=True)
            results.append(result)
        except Exception as e:
            errors.append(e)

    threads = [threading.Thread(target=display_thread) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert len(errors) == 0, f"Concurrent reads had errors: {errors}"
    assert len(results) == 10


def test_concurrent_reads_filter():
    """Test concurrent filter_users calls."""
    users = sample_users[:100]
    results = []
    errors = []

    def filter_thread():
        try:
            result = filter_users(users, {"role": "Admin"})
            results.append(result)
        except Exception as e:
            errors.append(e)

    threads = [threading.Thread(target=filter_thread) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert len(errors) == 0, f"Concurrent filters had errors: {errors}"
    assert len(results) == 10

    # All results should be the same
    first_ids = {u["id"] for u in results[0]}
    for result in results[1:]:
        assert {u["id"] for u in result} == first_ids


def test_concurrent_reads_lookup():
    """Test concurrent get_user_by_id calls."""
    users = sample_users[:100]
    results = []
    errors = []

    def lookup_thread(uid):
        try:
            result = get_user_by_id(users, uid)
            results.append(result)
        except Exception as e:
            errors.append(e)

    threads = [
        threading.Thread(target=lookup_thread, args=(i,)) for i in range(1, 51)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert len(errors) == 0, f"Concurrent lookups had errors: {errors}"


def test_concurrent_export():
    """Test concurrent export operations."""
    users = sample_users[:50]
    results = []
    errors = []

    def export_thread():
        try:
            result = export_users_to_string(users)
            results.append(result)
        except Exception as e:
            errors.append(e)

    threads = [threading.Thread(target=export_thread) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert len(errors) == 0, f"Concurrent exports had errors: {errors}"
    assert len(results) == 5


def test_cache_thread_safety():
    """Test that cache remains consistent under concurrent access."""
    users = sample_users[:100]
    get_metrics().reset()

    def lookup_same_user(uid):
        """Lookup the same user repeatedly."""
        for _ in range(100):
            get_user_by_id(users, uid)

    threads = [threading.Thread(target=lookup_same_user, args=(5,)) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # After concurrent lookups, subsequent lookup should hit cache
    metrics = get_metrics()
    snapshot = metrics.snapshot()

    # Should have cache hits
    assert snapshot.cache_hits > 0, "Should have cache hits"
