"""Compact formatter: small, line-based stable output."""
from ..logging_utils import log_event


def format_compact(users):
    lines = []
    for u in users:
        # Handle non-dict malformed entries defensively
        if not isinstance(u, dict):
            log_event("format_error", user_id=None, message="non-dict user", action="skip")
            continue
        try:
            line = "ID={id} | NAME={name} | EMAIL={email} | ROLE={role} | STATUS={status} | JOIN_DATE={join_date} | LAST_LOGIN={last_login}".format(
                id=u.get("id", "N/A"),
                name=u.get("name", ""),
                email=u.get("email", ""),
                role=u.get("role", ""),
                status=u.get("status", ""),
                join_date=u.get("join_date", ""),
                last_login=u.get("last_login", ""),
            )
        except Exception as e:
            log_event("format_error", user_id=u.get("id"), message=str(e), action="skip")
            continue
        lines.append(line)
    return "\n".join(lines) + ("\n" if lines else "")
