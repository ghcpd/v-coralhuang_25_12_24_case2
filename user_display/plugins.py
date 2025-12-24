"""
Plugin system for extending user display module.
Allows registration of custom filters.
"""

from typing import Callable, Dict, Any
from .filters import Filter


class FilterPlugin(Filter):
    """Plugin-based custom filter."""

    def __init__(self, name: str, predicate: Callable[[Dict[str, Any]], bool]):
        self.name = name
        self.predicate = predicate

    def matches(self, user: Dict[str, Any]) -> bool:
        """Apply custom predicate."""
        try:
            return self.predicate(user)
        except Exception:
            return False


# Plugin registry
_plugins: Dict[str, FilterPlugin] = {}


def register_filter_plugin(
    name: str, predicate: Callable[[Dict[str, Any]], bool]
) -> FilterPlugin:
    """
    Register a custom filter plugin.

    Args:
        name: Unique plugin name
        predicate: Function that takes user dict and returns bool

    Returns:
        Registered FilterPlugin
    """
    plugin = FilterPlugin(name, predicate)
    _plugins[name] = plugin
    return plugin


def get_filter_plugin(name: str) -> FilterPlugin:
    """Get a registered filter plugin."""
    if name not in _plugins:
        raise ValueError(f"Unknown filter plugin: {name}")
    return _plugins[name]


def list_filter_plugins() -> Dict[str, FilterPlugin]:
    """List all registered filter plugins."""
    return dict(_plugins)


def unregister_filter_plugin(name: str) -> bool:
    """Unregister a filter plugin."""
    if name in _plugins:
        del _plugins[name]
        return True
    return False
