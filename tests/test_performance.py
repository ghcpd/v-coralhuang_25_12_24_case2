import time
from user_display_optimized import display_users, filter_users, get_user_by_id


def test_performance_big(big_users):
    users = big_users
    # Benchmark display
    t0 = time.perf_counter()
    _ = display_users(users, show_all=False, fmt="compact")
    t_display = (time.perf_counter() - t0) * 1000

    # Benchmark filter
    t0 = time.perf_counter()
    _ = filter_users(users, {"name": "User49999"}, workers=8)
    t_filter = (time.perf_counter() - t0) * 1000

    # Benchmark id lookup average
    t0 = time.perf_counter()
    for _ in range(100):
        get_user_by_id(users, 25000)
    t_id = (time.perf_counter() - t0) / 100 * 1000

    print(f"Display 50,000 users: {t_display:.2f} ms")
    print(f"Filter 50,000 users: {t_filter:.2f} ms")
    print(f"ID lookup (avg): {t_id:.2f} ms")

    # Soft asserts to encourage performance while avoiding flaky failures in envs
    assert t_display < 2000  # allow slower CI but should be reasonably fast
    assert t_filter < 2000
    assert t_id < 5
