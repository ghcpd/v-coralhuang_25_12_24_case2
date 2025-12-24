"""
Test API compatibility and basic functionality.
Ensures original public API works unchanged.
"""

import pytest
from user_display_optimized import (
    display_users,
    get_user_by_id,
    filter_users,
    export_users_to_string,
    sample_users,
)


def test_display_users_basic():
    """Test basic user display functionality."""
    users = sample_users[:5]
    result = display_users(users, show_all=True)

    # Should contain user data
    assert "ID=" in result
    assert "NAME=" in result
    assert "PROCESSED=" in result


def test_display_users_empty():
    """Test display with empty user list."""
    result = display_users([], show_all=True)
    assert "PROCESSED=0" in result


def test_display_users_no_summary():
    """Test display without summary."""
    users = sample_users[:3]
    result = display_users(users, show_all=False)
    assert "PROCESSED=" not in result


def test_get_user_by_id_found():
    """Test finding existing user."""
    users = sample_users[:10]
    user = get_user_by_id(users, 5)

    assert user is not None
    assert user["id"] == 5
    assert "name" in user
    assert "email" in user


def test_get_user_by_id_not_found():
    """Test looking up non-existent user."""
    users = sample_users[:10]
    user = get_user_by_id(users, 999)
    assert user is None


def test_filter_users_by_role():
    """Test filtering by role."""
    users = sample_users[:20]
    result = filter_users(users, {"role": "Admin"})

    assert len(result) > 0
    for user in result:
        assert user["role"] == "Admin"


def test_filter_users_by_status():
    """Test filtering by status."""
    users = sample_users[:20]
    result = filter_users(users, {"status": "Active"})

    assert len(result) > 0
    for user in result:
        assert user["status"] == "Active"


def test_filter_users_by_name_substring():
    """Test filtering by name substring (case-insensitive)."""
    users = sample_users[:20]
    result = filter_users(users, {"name": "user1"})

    # Should match User1, User10-19
    assert len(result) > 0


def test_filter_users_empty_result():
    """Test filter that matches no users."""
    users = sample_users[:10]
    result = filter_users(users, {"role": "NonExistentRole"})
    assert len(result) == 0


def test_export_users_to_string_basic():
    """Test user export."""
    users = sample_users[:5]
    result = export_users_to_string(users)

    # Should have markers
    assert "EXPORT_BEGIN" in result
    assert "EXPORT_END" in result
    assert "UserID:" in result
    assert "LastLoginParsed:" in result


def test_export_users_empty():
    """Test export with no users."""
    result = export_users_to_string([])
    assert "EXPORT_BEGIN" in result
    assert "EXPORT_END" in result


def test_api_preserves_user_structure():
    """Ensure returned users maintain expected structure."""
    users = sample_users[:5]
    displayed = display_users(users, show_all=False)

    # Get via ID and verify it has all fields
    user = get_user_by_id(users, 1)
    assert "id" in user
    assert "name" in user
    assert "email" in user
    assert "role" in user
    assert "status" in user
    assert "join_date" in user
    assert "last_login" in user
