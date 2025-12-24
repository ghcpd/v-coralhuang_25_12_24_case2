from user_display_optimized import display_users
import json


def test_json_output(sample_users):
    out = display_users(sample_users[:3], fmt="json")
    parsed = json.loads(out)
    assert isinstance(parsed, list)


def test_table_stable(sample_users):
    out = display_users(sample_users[:3], fmt="table")
    assert "NAME" in out and "EMAIL" in out


def test_compact_handles_malformed():
    users = [{"id": 1, "name": "A"}, "not-a-dict", {"id": 2, "name": None}]
    out = display_users(users, fmt="compact")
    # Should not raise and should include id 1 and 2
    assert "ID=1" in out and "ID=2" in out
