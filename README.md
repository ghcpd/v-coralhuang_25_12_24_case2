# user_display (Optimized)

Overview
- This repo refactors `user_display_original.py` into a modular, concurrency-safe, fault-tolerant package.
- Core modules live under `user_display/` and are required for functionality.

Structure
- `user_display/` contains:
  - `store.py` — thread-safe store and snapshots
  - `index.py` — id index with small LRU cache
  - `formatters/` — `compact`, `table`, `json` formatters
  - `filters/` — base filters and common filters
  - `validation/` — validation and repair routines
  - `plugins.py` — plugin registry for custom filters
  - `metrics.py` — runtime metrics with `snapshot()`
  - `logging_utils.py` — structured in-memory logs as `collected_logs`
  - `errors.py` — error classes
- `user_display_optimized.py` is a thin wrapper exposing original public API names.

Key behaviors
- Structured logs are available as `user_display.collected_logs` and can be printed directly.
- Metrics are available as `user_display.metrics.snapshot()`.
- Filtering supports case-insensitive and regex matching and plugin-provided filters.
- Validation is non-fatal: malformed records are repaired or skipped, a log entry is added, and metrics increment.

Running tests & benchmarks
- Run `./run_tests` (or `python run_tests.py`) — runs `pytest`, then prints metrics and recent logs.

Plugins
- Register filters via `user_display.plugins.register_filter(name, filter_obj)` where `filter_obj` implements `matches(user)`.

Design notes
- Core logic is not in `user_display_optimized.py` (thin wrapper only).
- Removing any module in `user_display/` will break the package, making review checks straightforward.
