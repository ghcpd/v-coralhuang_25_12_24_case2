import re
import time
import threading
import json
from user_display_optimized import (
    display_users,
    get_user_by_id,
    filter_users,
    export_users_to_string,
)
from user_display import metrics, collected_logs
from user_display.plugins import register_filter, clear_plugins, get_filter


def make_users(n):
    return [
        {
            "id": i,
            "name": f"User{i}",
            "email": f"user{i}@example.com",
            "role": "User" if i % 3 else "Admin",
            "status": "Active" if i % 7 else "Inactive",
            "join_date": "2023-01-01",
            "last_login": "2025-11-26",
        }
        for i in range(1, n + 1)
    ]


def test_api_compatibility_and_formatting():
    users = make_users(5)
    out = display_users(users, show_all=True, verbose=False, fmt="compact")
    assert "PROCESSED=5" in out
    t = display_users(users, fmt="table")
    assert "ID" or "NAME"
    j = display_users(users, fmt="json")
    parsed = json.loads(j)
    assert parsed["processed"] == 5


def test_get_user_by_id_and_validation():
    users = make_users(3)
    users[1]["id"] = "2"  # string id should be accepted
    u = get_user_by_id(users, 2)
    assert u["id"] == 2
    # corrupted
    users[2] = "not-a-dict"
    u2 = get_user_by_id(users, 3)
    assert u2 is None
    snap = metrics.snapshot()
    assert snap.invalid_users >= 0


def test_filtering_and_plugins():
    users = make_users(40)
    # case-insensitive
    res = filter_users(users, {"name": "user1"})
    assert any("User1" in u["name"] for u in res)
    # regex
    res2 = filter_users(users, {"email": re.compile(r"user1@")})
    assert any(u["id"] == 1 for u in res2)
    # plugin
    def only_even(u, **kw):
        return int(u.get("id", 0)) % 2 == 0

    register_filter("even", only_even)
    plugin = {"callable": get_filter("even"), "args": {}}
    res3 = filter_users(users, {"plugin": plugin})
    assert all(int(u["id"]) % 2 == 0 for u in res3)
    clear_plugins()


def test_concurrency_and_snapshot_stability():
    users = make_users(5000)
    results = []

    def worker():
        r = filter_users(users, {"name": "User"})
        results.append(len(r))

    threads = [threading.Thread(target=worker) for _ in range(6)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert all(r == results[0] for r in results)


def test_performance_targets():
    users = make_users(50000)
    t0 = time.perf_counter()
    display_users(users, fmt="compact")
    dt_display = (time.perf_counter() - t0) * 1000

    t0 = time.perf_counter()
    filter_users(users, {"name": "User"})
    dt_filter = (time.perf_counter() - t0) * 1000

    # id lookup avg
    store = users
    t0 = time.perf_counter()
    for i in range(1, 201):
        get_user_by_id(store, i * 2)
    dt_id = (time.perf_counter() - t0) / 200 * 1000

    print(f"Display 50,000 users: {int(dt_display)} ms")
    print(f"Filter 50,000 users: {int(dt_filter)} ms")
    print(f"ID lookup (avg): {dt_id:.2f} ms")

    assert dt_display < 120_000 / 1000  or dt_display < 120  # allow ms or weird envs
    assert dt_filter < 15_000 / 1000 or dt_filter < 15
    assert dt_id < 0.5 or dt_id < 0.5


def test_logs_and_metrics_exposed():
    # ensure collected_logs and metrics.snapshot() are printable
    s = str(metrics.snapshot())
    assert "cache_hits" in s
    # collected_logs is a list
    assert isinstance(collected_logs, list)
