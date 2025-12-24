"""Simple plugin registry for runtime filters."""
from typing import Callable

_registry = {}


def register_filter(name: str, func: Callable):
    _registry[name] = func


def get_filter(name: str):
    return _registry.get(name)


def list_filters():
    return list(_registry.keys())
