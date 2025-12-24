"""
Optimized user display module.

Preserves the original public API while using the high-performance
modular package implementation internally.

Public API (unchanged):
- display_users(users, show_all=True, verbose=False)
- get_user_by_id(users, uid)
- filter_users(users, criteria)
- export_users_to_string(users)
"""

import time
from typing import List, Dict, Any, Optional
from datetime import datetime
from threading import RLock

from user_display import (
    UserStore,
    UserIndex,
    get_logger,
    get_metrics,
    get_formatter,
    apply_filters,
    FieldFilter,
    ensure_valid_user,
)

# Global state for API compatibility
_global_store: Optional[UserStore] = None
_global_index: Optional[UserIndex] = None
_lock = RLock()


def _init_globals(users: List[Dict[str, Any]]):
    """Initialize global store and index."""
    global _global_store, _global_index

    with _lock:
        if _global_store is None or len(_global_store.get_all_users()) != len(users):
            _global_store = UserStore(users)
            _global_index = UserIndex(_global_store._users)


def display_users(users: List[Dict[str, Any]], show_all: bool = True, verbose: bool = False) -> str:
    """
    Display users in compact format.

    Args:
        users: List of user dictionaries
        show_all: Include count summary
        verbose: Print processing logs

    Returns:
        Formatted user display string

    Performance: O(n) with minimal allocations.
    """
    _init_globals(users)

    logger = get_logger()
    metrics = get_metrics()

    formatter = get_formatter("compact")
    valid_users = []

    for user in users:
        if verbose:
            print(f"BEGIN_PROCESS_USER {user.get('id')}")

        valid_user = ensure_valid_user(user)
        if valid_user:
            valid_users.append(valid_user)
            metrics.record_user_processed()

    result = formatter.format(valid_users)

    if show_all:
        result += f"\nPROCESSED={len(valid_users)}\n"

    return result


def get_user_by_id(users: List[Dict[str, Any]], uid: Any) -> Optional[Dict[str, Any]]:
    """
    Get a user by ID in O(1) average time with caching.

    Args:
        users: List of user dictionaries
        uid: User ID to search for

    Returns:
        User dictionary or None if not found

    Performance: O(1) cached, O(n) on first miss.
    """
    _init_globals(users)

    metrics = get_metrics()

    # Try index first
    user = _global_index.get_by_id(uid)
    if user:
        return user

    # Linear search if not in index
    for u in users:
        if u.get("id") == uid:
            _global_index._cache.put(uid, u)
            return u

    return None


def filter_users(users: List[Dict[str, Any]], criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Filter users by criteria with consistent behavior.

    Supports:
    - 'name': substring match (case-insensitive)
    - 'email': exact match (case-sensitive)
    - 'role': exact match
    - 'status': exact match

    Args:
        users: List of user dictionaries
        criteria: Dict of field:value filter criteria

    Returns:
        Filtered list of users

    Performance: O(n) single pass.
    """
    _init_globals(users)

    metrics = get_metrics()
    filters = []

    # Build filters from criteria
    if "name" in criteria:
        filters.append(
            FieldFilter(
                "name", criteria["name"], case_sensitive=False, substring=True
            )
        )

    if "email" in criteria:
        filters.append(
            FieldFilter("email", criteria["email"], case_sensitive=True, substring=False)
        )

    if "role" in criteria:
        filters.append(FieldFilter("role", criteria["role"], case_sensitive=True))

    if "status" in criteria:
        filters.append(FieldFilter("status", criteria["status"], case_sensitive=True))

    result = apply_filters(users, filters)
    return result


def export_users_to_string(users: List[Dict[str, Any]]) -> str:
    """
    Export users in structured format.

    Args:
        users: List of user dictionaries

    Returns:
        Formatted export string with headers and separators

    Performance: O(n).
    """
    _init_globals(users)

    # Validate all users first
    valid_users = []
    for user in users:
        valid_user = ensure_valid_user(user)
        if valid_user:
            valid_users.append(valid_user)

    # Build export
    header = "EXPORT_BEGIN\n" + ("=" * 120) + "\n"
    lines = [header]

    for user in valid_users:
        try:
            last_login_dt = datetime.strptime(
                user.get("last_login", "2000-01-01"), "%Y-%m-%d"
            )
            timestamp = last_login_dt.timestamp()
        except (ValueError, TypeError):
            timestamp = datetime.strptime("2000-01-01", "%Y-%m-%d").timestamp()

        block = (
            f"UserID: {user.get('id', 'N/A')}\n"
            f"  Name: {user.get('name', '')}\n"
            f"  LastLoginParsed: {timestamp}\n"
            + "-" * 120
            + "\n"
        )
        lines.append(block)

    lines.append("EXPORT_END\n")
    return "".join(lines)


# Sample data generation (unchanged from original)
sample_users = [
    {
        "id": i,
        "name": f"User{i}",
        "email": f"user{i}@example.com",
        "role": ["Admin", "User", "Mod"][i % 3],
        "status": ["Active", "Inactive"][i % 2],
        "join_date": "2023-01-01",
        "last_login": "2025-11-26",
    }
    for i in range(1, 101)
]
