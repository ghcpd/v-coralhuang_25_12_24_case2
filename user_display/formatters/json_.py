import json
from ..validation.validator import sanitize_user


def format_users(users, show_all=True, verbose=False):
    out = []
    for u in users:
        su = sanitize_user(u)
        if su is None:
            continue
        out.append(su)
    if show_all:
        return json.dumps({"processed": len(out), "users": out}, default=str)
    return json.dumps(out, default=str)
