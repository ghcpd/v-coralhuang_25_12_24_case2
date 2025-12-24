"""Plugin registry: allow registering custom filters."""
from threading import RLock

_plugins = {}
_lock = RLock()


def register_filter(name, filt):
    with _lock:
        _plugins[name] = filt


def unregister_filter(name):
    with _lock:
        _plugins.pop(name, None)


def get_filters():
    with _lock:
        return dict(_plugins)
