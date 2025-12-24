"""
Test filtering functionality comprehensively.
Tests all filter types and combinations.
"""

import pytest
from user_display import (
    FieldFilter,
    RegexFilter,
    CompositeFilter,
    apply_filters,
)
from user_display_optimized import sample_users


def test_field_filter_exact_match():
    """Test exact field matching."""
    filter_obj = FieldFilter("role", "Admin")
    user_admin = {"id": 1, "role": "Admin"}
    user_user = {"id": 2, "role": "User"}

    assert filter_obj.matches(user_admin)
    assert not filter_obj.matches(user_user)


def test_field_filter_case_insensitive():
    """Test case-insensitive matching."""
    filter_obj = FieldFilter("name", "john", case_sensitive=False)
    user1 = {"id": 1, "name": "John"}
    user2 = {"id": 2, "name": "JOHN"}
    user3 = {"id": 3, "name": "jane"}

    assert filter_obj.matches(user1)
    assert filter_obj.matches(user2)
    assert not filter_obj.matches(user3)


def test_field_filter_substring():
    """Test substring matching."""
    filter_obj = FieldFilter("email", "@example.com", substring=True)
    user1 = {"id": 1, "email": "john@example.com"}
    user2 = {"id": 2, "email": "jane@other.com"}

    assert filter_obj.matches(user1)
    assert not filter_obj.matches(user2)


def test_regex_filter():
    """Test regex pattern matching."""
    filter_obj = RegexFilter("email", r"user\d+@example\.com")
    user1 = {"id": 1, "email": "user123@example.com"}
    user2 = {"id": 2, "email": "admin@example.com"}

    assert filter_obj.matches(user1)
    assert not filter_obj.matches(user2)


def test_composite_filter_and():
    """Test AND composite filter."""
    filters = [
        FieldFilter("role", "Admin"),
        FieldFilter("status", "Active"),
    ]
    composite = CompositeFilter(filters, mode="AND")

    user_match = {"id": 1, "role": "Admin", "status": "Active"}
    user_no_match1 = {"id": 2, "role": "User", "status": "Active"}
    user_no_match2 = {"id": 3, "role": "Admin", "status": "Inactive"}

    assert composite.matches(user_match)
    assert not composite.matches(user_no_match1)
    assert not composite.matches(user_no_match2)


def test_composite_filter_or():
    """Test OR composite filter."""
    filters = [
        FieldFilter("role", "Admin"),
        FieldFilter("role", "Mod"),
    ]
    composite = CompositeFilter(filters, mode="OR")

    user_admin = {"id": 1, "role": "Admin"}
    user_mod = {"id": 2, "role": "Mod"}
    user_user = {"id": 3, "role": "User"}

    assert composite.matches(user_admin)
    assert composite.matches(user_mod)
    assert not composite.matches(user_user)


def test_apply_filters():
    """Test filter application to list."""
    users = sample_users[:20]
    filters = [FieldFilter("role", "Admin")]

    result = apply_filters(users, filters)

    assert len(result) <= len(users)
    for user in result:
        assert user["role"] == "Admin"


def test_apply_filters_empty():
    """Test filter with empty filter list."""
    users = sample_users[:10]
    result = apply_filters(users, [])

    assert result == users


def test_filter_with_missing_fields():
    """Test filtering when users have missing fields."""
    users = [
        {"id": 1, "role": "Admin"},  # missing other fields
        {"id": 2, "role": "User", "status": "Active"},
    ]
    filters = [FieldFilter("role", "Admin")]

    result = apply_filters(users, filters)
    assert len(result) == 1
    assert result[0]["id"] == 1
