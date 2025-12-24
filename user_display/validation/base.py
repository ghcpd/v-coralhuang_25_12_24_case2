"""Validation and light repair routines for user records."""
from datetime import datetime
from ..errors import ValidationError
from ..logging_utils import log_event
from ..metrics import metrics


def _parse_date(s):
    try:
        return datetime.strptime(s, "%Y-%m-%d")
    except Exception:
        return None


def validate_user(u):
    """Return (valid_bool, repaired_user_or_none)."""
    if not isinstance(u, dict):
        log_event("validation_error", user_id=None, message="not a dict", action="skip")
        metrics.incr("invalid_users")
        return False, None

    # id must be int
    uid = u.get("id")
    if not isinstance(uid, int):
        try:
            uid = int(uid)
        except Exception:
            log_event("validation_error", user_id=uid, message="invalid id", action="skip")
            metrics.incr("invalid_users")
            return False, None

    # sanitize strings
    name = u.get("name")
    if name is None:
        name = ""

    email = u.get("email")
    if email is None:
        email = ""

    last_login = u.get("last_login")
    parsed = _parse_date(last_login) if isinstance(last_login, str) else None

    repaired = {
        "id": uid,
        "name": str(name),
        "email": str(email),
        "role": u.get("role", "User"),
        "status": u.get("status", "Active"),
        "join_date": u.get("join_date", "1970-01-01"),
        "last_login": parsed.strftime("%Y-%m-%d") if parsed else u.get("last_login", ""),
    }

    # If last_login invalid, log and keep raw string / empty
    if parsed is None and last_login:
        log_event("validation_warning", user_id=uid, message="invalid date", action="kept_raw")
        metrics.incr("invalid_users")

    return True, repaired


def repair_user(u):
    """Attempt a repair and return repaired dict or None."""
    ok, repaired = validate_user(u)
    return repaired if ok else None
