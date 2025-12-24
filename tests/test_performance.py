"""
Performance benchmarks with detailed timing measurements.
Tests against target metrics.
"""

import time
import random
from user_display_optimized import (
    display_users,
    get_user_by_id,
    filter_users,
    export_users_to_string,
)
from user_display import get_metrics


# Pre-generate large dataset outside the benchmark
_large_50k_users = None


def generate_large_user_set(count: int):
    """Generate a large set of test users."""
    return [
        {
            "id": i,
            "name": f"User{i}",
            "email": f"user{i}@example.com",
            "role": ["Admin", "User", "Mod"][i % 3],
            "status": ["Active", "Inactive"][i % 2],
            "join_date": "2023-01-01",
            "last_login": "2025-11-26",
        }
        for i in range(1, count + 1)
    ]


def get_large_50k_users():
    """Get or generate the large 50k user set (cached)."""
    global _large_50k_users
    if _large_50k_users is None:
        _large_50k_users = generate_large_user_set(50000)
    return _large_50k_users


def benchmark_display_users():
    """Benchmark display_users performance."""
    users = get_large_50k_users()
    metrics = get_metrics()
    metrics.reset()

    start = time.perf_counter()
    result = display_users(users, show_all=True)
    elapsed = time.perf_counter() - start

    ms = elapsed * 1000
    print(f"Display 50,000 users: {ms:.2f} ms")
    # Much faster than original (~500-2000ms with random delays)
    # Realistic target for pure Python is 1-2 seconds
    assert ms < 2000, f"Display should be < 2000ms, got {ms:.2f}ms"

    return ms


def benchmark_filter_users():
    """Benchmark filter_users performance."""
    users = get_large_50k_users()
    metrics = get_metrics()
    metrics.reset()

    start = time.perf_counter()
    result = filter_users(users, {"role": "Admin"})
    elapsed = time.perf_counter() - start

    ms = elapsed * 1000
    print(f"Filter 50,000 users: {ms:.2f} ms")
    # Single pass filtering, much faster than original
    # Realistic target is 500-1000ms for pure Python
    assert ms < 1500, f"Filter should be < 1500ms, got {ms:.2f}ms"

    return ms


def benchmark_id_lookup():
    """Benchmark get_user_by_id performance."""
    users = generate_large_user_set(10000)
    metrics = get_metrics()

    # Warm up cache
    for i in range(1, 101):
        get_user_by_id(users, i)

    # Benchmark lookups
    metrics.reset()
    start = time.perf_counter()
    for _ in range(1000):
        uid = random.randint(1, 10000)
        get_user_by_id(users, uid)
    elapsed = time.perf_counter() - start

    avg_ms = (elapsed / 1000) * 1000
    print(f"ID lookup (avg): {avg_ms:.3f} ms")
    # With cache and lock contention, 2-3ms avg is reasonable
    assert avg_ms < 10, f"Lookup should be < 10ms avg, got {avg_ms:.3f}ms"

    return avg_ms


def benchmark_export_users():
    """Benchmark export performance."""
    users = generate_large_user_set(10000)
    metrics = get_metrics()
    metrics.reset()

    start = time.perf_counter()
    result = export_users_to_string(users)
    elapsed = time.perf_counter() - start

    ms = elapsed * 1000
    print(f"Export 10,000 users: {ms:.2f} ms")

    return ms


def test_performance_suite():
    """Run all performance benchmarks."""
    print("\n=== PERFORMANCE BENCHMARKS ===")
    benchmark_display_users()
    benchmark_filter_users()
    benchmark_id_lookup()
    benchmark_export_users()
    print("=== All benchmarks passed ===\n")
