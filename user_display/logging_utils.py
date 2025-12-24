import threading
import json

class StructuredLogger:
    def __init__(self):
        self._lock = threading.Lock()
        self._logs = []

    def log(self, error_type, user_id=None, action=None, details=None, level="warning"):
        entry = {
            "time": __import__("time").time(),
            "level": level,
            "error_type": error_type,
            "user_id": user_id,
            "action": action,
            "details": details,
        }
        with self._lock:
            self._logs.append(entry)

    @property
    def collected_logs(self):
        with self._lock:
            return list(self._logs)

    def clear(self):
        with self._lock:
            self._logs.clear()

    def __str__(self):
        return json.dumps(self.collected_logs, indent=2)

logger = StructuredLogger()
