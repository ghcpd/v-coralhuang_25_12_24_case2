from ..validation.validator import sanitize_user


def format_users(users, show_all=True, verbose=False):
    lines = []
    count = 0
    for u in users:
        s = _format_one(u)
        if s is None:
            continue
        lines.append(s)
        count += 1
    if show_all:
        lines.append(f"PROCESSED={count}")
    return "\n".join(lines) + ("\n" if lines else "")


def _format_one(u):
    su = sanitize_user(u)
    if su is None:
        return None
    return f"ID={su['id']} | NAME={su['name']} | EMAIL={su['email']} | ROLE={su.get('role','')} | STATUS={su.get('status','')} | LAST_LOGIN={su.get('last_login','')}"
