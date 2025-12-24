"""
Test validation and error recovery.
Ensures robustness against corrupted data.
"""

import pytest
from user_display import (
    validate_user,
    repair_user,
    ensure_valid_user,
)
from user_display.logging_utils import get_logger


def test_validate_user_valid():
    """Test validation of correct user."""
    user = {
        "id": 1,
        "name": "John",
        "email": "john@example.com",
        "role": "Admin",
        "status": "Active",
        "join_date": "2023-01-01",
        "last_login": "2025-11-26",
    }
    is_valid, error = validate_user(user)
    assert is_valid
    assert error is None


def test_validate_user_missing_id():
    """Test validation fails for missing ID."""
    user = {
        "name": "John",
        "email": "john@example.com",
        "role": "Admin",
        "status": "Active",
        "join_date": "2023-01-01",
        "last_login": "2025-11-26",
    }
    is_valid, error = validate_user(user)
    assert not is_valid
    assert "id" in error.lower()


def test_validate_user_missing_field():
    """Test validation fails for missing required field."""
    user = {
        "id": 1,
        "name": "John",
        # missing email
        "role": "Admin",
        "status": "Active",
        "join_date": "2023-01-01",
        "last_login": "2025-11-26",
    }
    is_valid, error = validate_user(user)
    assert not is_valid
    assert "email" in error.lower()


def test_validate_user_invalid_date():
    """Test validation fails for invalid date format."""
    user = {
        "id": 1,
        "name": "John",
        "email": "john@example.com",
        "role": "Admin",
        "status": "Active",
        "join_date": "not-a-date",
        "last_login": "2025-11-26",
    }
    is_valid, error = validate_user(user)
    assert not is_valid
    assert "date" in error.lower() or "join_date" in error.lower()


def test_validate_user_not_dict():
    """Test validation fails for non-dict user."""
    is_valid, error = validate_user("not a dict")
    assert not is_valid


def test_repair_user_missing_fields():
    """Test repair fills in missing fields with defaults."""
    user = {"id": 1, "name": "John"}  # missing many fields
    
    get_logger().clear()  # Clear logs before test
    repaired, was_repaired = repair_user(user)

    assert repaired is not None
    assert was_repaired
    assert "email" in repaired
    assert "role" in repaired
    assert "status" in repaired
    assert "join_date" in repaired
    assert "last_login" in repaired


def test_repair_user_invalid_date():
    """Test repair fixes invalid dates."""
    user = {
        "id": 1,
        "name": "John",
        "email": "john@example.com",
        "role": "Admin",
        "status": "Active",
        "join_date": "invalid",
        "last_login": "2025-11-26",
    }
    repaired, was_repaired = repair_user(user)

    assert repaired is not None
    assert repaired["join_date"] == "2000-01-01"


def test_repair_user_missing_id():
    """Test repair cannot fix missing ID."""
    user = {
        "name": "John",
        "email": "john@example.com",
        "role": "Admin",
        "status": "Active",
        "join_date": "2023-01-01",
        "last_login": "2025-11-26",
    }
    repaired, was_repaired = repair_user(user)
    assert repaired is None


def test_ensure_valid_user_already_valid():
    """Test ensure_valid_user returns valid users unchanged."""
    user = {
        "id": 1,
        "name": "John",
        "email": "john@example.com",
        "role": "Admin",
        "status": "Active",
        "join_date": "2023-01-01",
        "last_login": "2025-11-26",
    }
    result = ensure_valid_user(user)
    assert result == user


def test_ensure_valid_user_repairs():
    """Test ensure_valid_user repairs invalid users."""
    user = {"id": 1, "name": "John"}
    get_logger().clear()
    
    result = ensure_valid_user(user)
    assert result is not None
    assert result["id"] == 1


def test_ensure_valid_user_unrecoverable():
    """Test ensure_valid_user returns None for unrecoverable."""
    user = {"name": "John"}  # no ID, unrecoverable
    result = ensure_valid_user(user)
    assert result is None
