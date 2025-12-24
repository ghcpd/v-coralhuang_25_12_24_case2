from user_display import metrics, collected_logs
from user_display_optimized import display_users


def test_validation_and_logs():
    bad = [{"id": "not-int", "name": "A"}, {"foo": "bar"}]
    out = display_users(bad, fmt="compact")
    snap = metrics.snapshot()
    assert snap["invalid_users"] >= 1
    # ensure logs are collectable
    assert isinstance(collected_logs, list)
