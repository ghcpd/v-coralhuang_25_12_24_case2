"""Plugin registration for custom filters."""
from typing import Callable
from .logging_utils import get_logger

logger = get_logger("user_display.plugins")

_REGISTERED = {}


def register_filter(name: str, fn: Callable[[dict], bool]):
    """Register a filter callable that receives a user dict and returns bool."""
    if name in _REGISTERED:
        raise KeyError(name)
    _REGISTERED[name] = fn
    logger.info("plugin_registered", extra={"plugin": name})


def get_filter(name: str):
    return _REGISTERED.get(name)


def clear_plugins():
    _REGISTERED.clear()
