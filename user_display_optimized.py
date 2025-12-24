"""Optimized public API (thin wrapper). Core logic lives in `user_display` package."""
from user_display import (
    UserStore,
    format_compact,
    format_table,
    format_json,
    metrics,
    log_event,
    collected_logs,
)
from user_display.filters.base import filter_users_conservative
from user_display.filters.case_filter import CaseInsensitiveFilter
from user_display.filters.regex_filter import RegexFilter
from user_display.plugins import get_filters


# Preserve existing API signatures while adding optional args for new features

def display_users(users, show_all=True, verbose=False, fmt="compact"):
    """Display users in requested format. Backwards compatible with original signature.

    Args:
        users: iterable of user dicts or a UserStore
        show_all: if True append processed count
        verbose: (ignored by optimized API) kept for compatibility
        fmt: one of 'compact', 'table', 'json'
    """
    # Accept either list or UserStore
    if isinstance(users, UserStore):
        snapshot = users.snapshot()
    else:
        # Validate and repair on-the-fly via a temporary store so metrics and logs
        # reflect invalid/malformed records
        tmp = UserStore(list(users))
        snapshot = tmp.snapshot()

    if fmt == "compact":
        out = format_compact(snapshot)
    elif fmt == "table":
        out = format_table(snapshot)
    elif fmt == "json":
        out = format_json(snapshot)
    else:
        out = format_compact(snapshot)

    # For JSON format, keep the output strictly JSON (no trailing PROCESSED line)
    if fmt != "json" and show_all:
        out += f"PROCESSED={len(snapshot)}\n"
    return out


def get_user_by_id(users, uid):
    """Deterministic fast lookup. Accepts list or UserStore."""
    if isinstance(users, UserStore):
        return users.get_by_id(uid)
    # fallback to linear scan but deterministic
    for u in users:
        if isinstance(u, dict) and u.get("id") == uid:
            return u
    return None


def filter_users(users, criteria, case_sensitive=False, regex=False, workers=4):
    """Filter users using validators and parallel, deterministic processing.

    criteria: dict of field -> match value
    case_sensitive: for substring matches
    regex: whether to interpret values as regex patterns
    workers: number of worker threads for filtering
    """
    # Accept UserStore or list
    if isinstance(users, UserStore):
        snapshot = users.snapshot()
    else:
        snapshot = list(users)

    # Build filters: start with criteria
    class CompositeFilter:
        def matches(self, user):
            for k, v in criteria.items():
                val = user.get(k, "")
                if regex:
                    f = RegexFilter(k, v)
                    if not f.matches(user):
                        return False
                else:
                    if case_sensitive:
                        if str(v) not in str(val):
                            return False
                    else:
                        if str(v).lower() not in str(val).lower():
                            return False
            # apply plugins (AND semantics)
            for name, plugin in get_filters().items():
                try:
                    if hasattr(plugin, "matches"):
                        if not plugin.matches(user):
                            return False
                except Exception:
                    # plugin errors do not crash
                    continue
            return True

    filt = CompositeFilter()
    return filter_users_conservative(snapshot, filt, workers=workers)


def export_users_to_string(users):
    # Keep exporter stable and deterministic: use compact + header
    if isinstance(users, UserStore):
        snapshot = users.snapshot()
    else:
        snapshot = list(users)

    parts = ["EXPORT_BEGIN\n" + ("=" * 80) + "\n"]
    for u in sorted(snapshot, key=lambda x: x.get("id") if isinstance(x, dict) else 0):
        parts.append(f"UserID: {u.get('id', 'N/A')}\n")
        parts.append(f"  Name: {u.get('name', '')}\n")
        parts.append(f"  LastLogin: {u.get('last_login', '')}\n")
        parts.append("-" * 80 + "\n")
    parts.append("EXPORT_END\n")
    return "".join(parts)


# Keep names available for tests and reviewers
__all__ = ["display_users", "get_user_by_id", "filter_users", "export_users_to_string", "metrics", "collected_logs"]