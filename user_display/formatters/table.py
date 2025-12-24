def format_table(users: list[dict], show_all: bool = True) -> str:
    # stable column order
    cols = ["id", "name", "email", "role", "status", "join_date", "last_login"]
    # compute widths robustly
    widths = {c: max(len(c), 2) for c in cols}
    rows = []
    for u in users:
        row = {c: str(u.get(c, "")) for c in cols}
        for c in cols:
            widths[c] = max(widths[c], len(row[c]))
        rows.append(row)
    # header
    header = " | ".join(c.upper().ljust(widths[c]) for c in cols)
    sep = "-+-".join("-" * widths[c] for c in cols)
    body = "\n".join(" | ".join(row[c].ljust(widths[c]) for c in cols) for row in rows)
    out = header + "\n" + sep
    if body:
        out += "\n" + body
    if show_all:
        out += f"\nPROCESSED={len(rows)}"
    return out + "\n"
