import json
from user_display_optimized import display_users, get_user_by_id, filter_users, export_users_to_string


def test_display_basic(sample_users):
    out = display_users(sample_users, show_all=True, fmt="compact")
    assert "PROCESSED=" in out


def test_export_parseable(sample_users):
    out = export_users_to_string(sample_users[:5])
    assert out.startswith("EXPORT_BEGIN")


def test_get_user_by_id(sample_users):
    u = get_user_by_id(sample_users, 3)
    assert u and u["id"] == 3


def test_filter_simple(sample_users):
    res = filter_users(sample_users, {"name": "User1"}, case_sensitive=False)
    assert any("User1" in u.get("name") for u in res)
