from user_display.filters.base import Filter

class PluginManager:
    def __init__(self):
        self._filters = {}

    def register_filter(self, name, filter_class):
        if not issubclass(filter_class, Filter):
            raise ValueError("Filter must inherit from Filter")
        self._filters[name] = filter_class

    def get_filter(self, name, *args, **kwargs):
        if name not in self._filters:
            raise ValueError(f"Filter {name} not registered")
        return self._filters[name](*args, **kwargs)

plugin_manager = PluginManager()