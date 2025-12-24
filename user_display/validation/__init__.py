"""
User validation and repair module.
Handles corrupted or missing user data gracefully.
"""

from typing import Dict, Any, Tuple, Optional
from ..errors import ValidationError, CorruptedUserError
from ..logging_utils import get_logger
from ..metrics import get_metrics
from datetime import datetime


REQUIRED_FIELDS = {"id", "name", "email", "role", "status", "join_date", "last_login"}
OPTIONAL_FIELDS = set()


def validate_user(user: Any) -> Tuple[bool, Optional[str]]:
    """
    Validate a user object.

    Returns:
        (is_valid, error_message)
    """
    if not isinstance(user, dict):
        return False, "User is not a dictionary"

    if "id" not in user:
        return False, "Missing required field: id"

    for field in REQUIRED_FIELDS:
        if field not in user:
            return False, f"Missing required field: {field}"

    # Validate timestamp fields
    for field in ["join_date", "last_login"]:
        try:
            if isinstance(user[field], str):
                datetime.strptime(user[field], "%Y-%m-%d")
        except (ValueError, TypeError):
            return False, f"Invalid date format in {field}: {user[field]}"

    return True, None


def repair_user(user: Any) -> Tuple[Optional[Dict[str, Any]], bool]:
    """
    Attempt to repair a corrupted user object.

    Returns:
        (repaired_user, was_repaired)
    """
    logger = get_logger()
    metrics = get_metrics()

    if not isinstance(user, dict):
        metrics.record_invalid_user()
        logger.log(
            "validation_failure",
            recovery_action="skipped_non_dict",
            details={"type": str(type(user))},
        )
        return None, False

    user_id = user.get("id")

    # Try to extract minimal valid user
    repaired = {"id": user_id}

    # Fill in defaults for missing fields
    for field in REQUIRED_FIELDS:
        if field not in user:
            if field == "id" and user_id is None:
                metrics.record_invalid_user()
                logger.log(
                    "validation_failure",
                    recovery_action="skipped_missing_id",
                )
                return None, False

            if field == "name":
                repaired[field] = f"User{user_id}" if user_id else "Unknown"
            elif field == "email":
                repaired[field] = f"user{user_id}@example.com" if user_id else "unknown@example.com"
            elif field == "role":
                repaired[field] = "User"
            elif field == "status":
                repaired[field] = "Inactive"
            elif field in ["join_date", "last_login"]:
                repaired[field] = "2000-01-01"
        else:
            # Validate timestamp if present
            if field in ["join_date", "last_login"]:
                try:
                    if isinstance(user[field], str):
                        datetime.strptime(user[field], "%Y-%m-%d")
                        repaired[field] = user[field]
                    else:
                        repaired[field] = "2000-01-01"
                except (ValueError, TypeError):
                    repaired[field] = "2000-01-01"
            else:
                repaired[field] = user[field]

    metrics.record_recovery()
    logger.log(
        "recovery",
        user_id=user_id,
        recovery_action="repaired_user",
        details={"fields_repaired": len(REQUIRED_FIELDS) - len(user)},
    )

    return repaired, True


def ensure_valid_user(user: Any) -> Optional[Dict[str, Any]]:
    """
    Ensure a user is valid, repairing if necessary.

    Returns:
        Valid user dict or None if unrecoverable.
    """
    is_valid, _ = validate_user(user)
    if is_valid:
        return user

    repaired, was_repaired = repair_user(user)
    return repaired
