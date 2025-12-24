"""Validation and repair routines for user records."""
from datetime import datetime
from ..logging_utils import get_logger
from ..metrics import Metrics

logger = get_logger("user_display.validation")
metrics = Metrics.get_instance()

REQUIRED_FIELDS = {
    "id": int,
    "name": str,
    "email": str,
    "role": str,
    "status": str,
}


def validate_user(u: dict) -> tuple[bool, dict]:
    """Validate and attempt to repair a user dict.

    Returns (is_valid_after_repair, repaired_user)
    """
    if not isinstance(u, dict):
        logger.warning("validation_failed", extra={"error": "not_a_dict"})
        metrics.incr("invalid_users")
        return False, {}

    out = u.copy()
    repaired = False

    # id
    try:
        out["id"] = int(out.get("id"))
    except Exception:
        logger.warning(
            "validation_failed",
            extra={"error": "invalid_id", "user": out.get("id")},
        )
        metrics.incr("invalid_users")
        return False, {}

    # strings
    for k, t in REQUIRED_FIELDS.items():
        val = out.get(k)
        if val is None:
            out[k] = "" if t is str else 0
            repaired = True
            logger.info(
                "repaired_missing_field",
                extra={"error": "missing_field", "field": k, "id": out.get("id")},
            )
    # join_date and last_login: normalize to yyyy-mm-dd if possible
    for dt_key in ("join_date", "last_login"):
        v = out.get(dt_key)
        if not v:
            out[dt_key] = "1970-01-01"
            repaired = True
            continue
        if isinstance(v, str):
            try:
                datetime.strptime(v, "%Y-%m-%d")
            except Exception:
                # try common alternatives
                try:
                    parsed = datetime.fromisoformat(v)
                    out[dt_key] = parsed.strftime("%Y-%m-%d")
                    repaired = True
                    logger.info(
                        "repaired_date_format",
                        extra={"field": dt_key, "id": out.get("id")},
                    )
                except Exception:
                    out[dt_key] = "1970-01-01"
                    repaired = True
                    logger.warning(
                        "invalid_date_replaced",
                        extra={"field": dt_key, "id": out.get("id")},
                    )
    return True, out
