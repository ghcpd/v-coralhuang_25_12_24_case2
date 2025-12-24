def format_compact(users: list[dict], show_all: bool = True) -> str:
    parts = []
    cnt = 0
    for u in users:
        # safe access
        parts.append(
            f"ID={u.get('id','N/A')} | NAME={u.get('name','')} | EMAIL={u.get('email','')} | ROLE={u.get('role','')} | STATUS={u.get('status','')}"
        )
        cnt += 1
    if show_all:
        parts.append(f"PROCESSED={cnt}")
    return "\n".join(parts) + ("\n" if parts else "")
