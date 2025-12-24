"""JSON formatter for users."""
import json
from ..logging_utils import log_event


def format_json(users):
    try:
        return json.dumps(list(users), default=str) + "\n"
    except Exception as e:
        # Serialize carefully: fall back to safe mapping
        safe = []
        for u in users:
            try:
                safe.append({k: v for k, v in u.items()})
            except Exception as ex:
                log_event("format_error", user_id=u.get("id"), message=str(ex), action="skip")
                continue
        return json.dumps(safe, default=str) + "\n"
