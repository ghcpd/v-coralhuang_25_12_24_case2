# user_display (refactor)

What changed
- Replaced chaotic single-file implementation with a modular package under `user_display/`.
- Public compatibility preserved in `user_display_optimized.py` (same API functions exposed).
- Core logic moved into modules: validation, formatters, filters, store, metrics, logging, plugins.

Where performance comes from
- O(1) id lookups via cached maps in `store` and list->id cache.
- Vectorized/string-join formatting (no per-record sleeps or repeated serialization).
- Parallelized filtering using a thread pool for large sets.

Plugins
- Register runtime filters with `user_display.plugins.register_filter(name, func)`
- Use via `filter_users(users, {}, plugin="name")`

Logs & Metrics
- Structured in-memory logs available at `user_display.logging_utils.logger.collected_logs`.
- Metrics available via `user_display.metrics.metrics.snapshot()` and include cache hits/misses, invalid users, filtered users, and current filter worker count.

Running tests / verification
- One-step verification: `./run_tests` (or `python run_tests` on Windows)
- The run prints unit tests, performance benchmark output, then metrics and logs summary.

Files of interest
- `user_display_optimized.py` — public API (thin facade)
- `user_display/` — core implementation modules
- `tests/` — reviewer-friendly tests including benchmarks
- `run_tests` — one-click verification
