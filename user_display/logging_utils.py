"""Simple structured in-memory logging utility for tests and review."""
from threading import RLock

collected_logs = []
_lock = RLock()


def log_event(event_type, user_id=None, message=None, action=None, extra=None):
    """Append a structured log event."""
    entry = {
        "time": __import__("time").time(),
        "type": event_type,
        "user_id": user_id,
        "message": message,
        "action": action,
        "extra": extra,
    }
    with _lock:
        collected_logs.append(entry)
    return entry
