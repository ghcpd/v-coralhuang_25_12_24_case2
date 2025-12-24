from ..validation.validator import sanitize_user

COLUMNS = ["id", "name", "email", "role", "status", "last_login"]


def format_users(users, show_all=True, verbose=False):
    rows = []
    for u in users:
        su = sanitize_user(u)
        if su is None:
            continue
        rows.append([str(su.get(c, "")) for c in COLUMNS])

    # compute column widths
    widths = [max(len(col), *(len(r[i]) for r in rows) if rows else [len(col)]) for i, col in enumerate([c.upper() for c in COLUMNS])]

    header = " | ".join(col.ljust(widths[i]) for i, col in enumerate([c.upper() for c in COLUMNS]))
    separator = "-" * len(header)
    body = []
    for r in rows:
        body.append(" | ".join(r[i].ljust(widths[i]) for i in range(len(COLUMNS))))

    out = header + "\n" + separator + "\n" + ("\n".join(body) + "\n" if body else "")
    if show_all:
        out += f"PROCESSED={len(rows)}\n"
    return out
