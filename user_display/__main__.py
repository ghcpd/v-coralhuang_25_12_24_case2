"""Convenience runner for quick manual checks."""
from .store import UserStore
from . import metrics, collected_logs


def demo(users):
    s = UserStore(users)
    print(s.export_to_string(fmt="compact")[:200])
    print(metrics.snapshot())
    print(collected_logs[:5])
