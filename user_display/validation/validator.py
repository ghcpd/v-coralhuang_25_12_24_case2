from datetime import datetime
from ..metrics import metrics
from ..logging_utils import logger

REQUIRED_FIELDS = {"id": int, "name": str, "email": str}


def sanitize_user(u):
    """Validate and sanitize a user record. Returns sanitized dict or None if unrecoverable."""
    if not isinstance(u, dict):
        metrics.incr("invalid_users")
        logger.log("validation_error", user_id=None, action="skip", details="not a dict")
        return None

    out = {}
    uid = u.get("id")
    out["id"] = uid if isinstance(uid, int) else None

    # basic fields
    out["name"] = str(u.get("name") or "")
    out["email"] = str(u.get("email") or "")
    out["role"] = str(u.get("role") or "")
    out["status"] = str(u.get("status") or "")
    out["join_date"] = str(u.get("join_date") or "")

    # last_login: fast validation — avoid expensive parsing for well-formed ISO-like strings
    last = u.get("last_login")
    if last and isinstance(last, str) and len(last) == 10 and last[4] == "-" and last[7] == "-" and all(ch.isdigit() for ch in (last[:4]+last[5:7]+last[8:])):
        # likely valid YYYY-MM-DD — accept without calling strptime for speed
        out["last_login"] = last
    else:
        try:
            if last:
                datetime.strptime(last, "%Y-%m-%d")
                out["last_login"] = last
            else:
                out["last_login"] = ""
        except Exception:
            metrics.incr("invalid_users")
            logger.log(
                "invalid_timestamp",
                user_id=uid,
                action="reset_last_login",
                details={"value": last},
            )
            out["last_login"] = ""

    # id is required to be usable; if missing, mark invalid and skip
    if out["id"] is None:
        metrics.incr("invalid_users")
        logger.log("missing_id", user_id=None, action="skip", details={"raw": u})
        return None

    return out
