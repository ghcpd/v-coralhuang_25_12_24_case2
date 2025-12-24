# User Display Refactor

This project refactors the original `user_display_original.py` into a modular, high-performance system.

## Changes

- Moved logic to `user_display/` package for modularity.
- Added validation, logging, metrics.
- Improved performance by removing O(n^2) operations, random sleeps, and using efficient data structures.
- Added support for multiple formats: compact, table, json.
- Enhanced filtering with regex, case sensitivity, and plugins.
- Made it concurrency-safe with locks.
- Added fault tolerance for malformed data.

## Performance Improvements

- Used dict for O(1) ID lookups.
- String joining instead of concatenation.
- Removed unnecessary computations.
- Parallel-safe operations.

## Plugins

Plugins allow extending filters without modifying core code.

Example:
```python
from user_display.plugins import plugin_manager
from user_display.filters.base import Filter

class MyFilter(Filter):
    def matches(self, user):
        return user.get('name', '').startswith('A')

plugin_manager.register_filter('starts_with_a', MyFilter)
# Then use in filter_users: {"plugin": "starts_with_a"}
```

## Logs and Metrics

Logs are structured JSON for easy parsing.

Metrics include cache hits/misses, invalid users, etc.

Run `python run_tests.py` to see outputs.