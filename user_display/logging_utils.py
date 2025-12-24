"""Structured, in-memory logging utilities for easy inspection in tests."""
import logging
import threading

COLLECTED_LOGS = []
_COLLECTED_LOCK = threading.Lock()

class InMemoryStructuredHandler(logging.Handler):
    def emit(self, record: logging.LogRecord) -> None:
        try:
            payload = {
                "level": record.levelname,
                "msg": record.getMessage(),
                **(getattr(record, "extra", {}) or {}),
            }
        except Exception:
            payload = {"level": "ERROR", "msg": "unserializable-log"}
        with _COLLECTED_LOCK:
            COLLECTED_LOGS.append(payload)


def get_logger(name: str):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    # avoid adding handler multiple times in interactive runs
    if not any(isinstance(h, InMemoryStructuredHandler) for h in logger.handlers):
        logger.addHandler(InMemoryStructuredHandler())
    return logger
