import json


def format_json(users: list[dict], show_all: bool = True) -> str:
    payload = {"users": users}
    if show_all:
        payload["processed"] = len(users)
    return json.dumps(payload, default=str)
