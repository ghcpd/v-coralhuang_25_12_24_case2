"""Simple ASCII table formatter forgiving missing fields."""
from ..logging_utils import log_event


def format_table(users, widths=(6, 20, 25, 8, 8, 12, 12)):
    cols = ["ID", "NAME", "EMAIL", "ROLE", "STATUS", "JOIN_DATE", "LAST_LOGIN"]
    header = " | ".join(c.ljust(w) for c, w in zip(cols, widths))
    sep = "-" * len(header)
    lines = [header, sep]
    for u in users:
        try:
            row = [
                str(u.get("id", "N/A"))[: widths[0]].ljust(widths[0]),
                str(u.get("name", ""))[: widths[1]].ljust(widths[1]),
                str(u.get("email", ""))[: widths[2]].ljust(widths[2]),
                str(u.get("role", ""))[: widths[3]].ljust(widths[3]),
                str(u.get("status", ""))[: widths[4]].ljust(widths[4]),
                str(u.get("join_date", ""))[: widths[5]].ljust(widths[5]),
                str(u.get("last_login", ""))[: widths[6]].ljust(widths[6]),
            ]
            lines.append(" | ".join(row))
        except Exception as e:
            log_event("format_error", user_id=u.get("id"), message=str(e), action="skip")
            continue
    return "\n".join(lines) + ("\n" if users else "")
