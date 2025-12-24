# user_display (refactor)

What changed
- The single-file chaotic implementation was refactored into a small package: modular, thread-safe, and testable.
- Public API preserved in `user_display_optimized.py` so existing callers keep working.

Where performance comes from
- Fast id-index (O(1) lookups) and lightweight snapshot views for concurrent readers.
- Efficient string building and optional parallel filtering for large datasets.

Plugins
- Register a custom filter with `user_display.plugins.register_filter(name, callable)`.
- Use by passing `{"plugin": {"callable": get_filter(name), "args": {{}}}}` to `filter_users`.

Logs & metrics
- Structured in-memory logs are available as `user_display.collected_logs` (printable list).
- Metrics singleton available as `user_display.metrics`; call `user_display.metrics.snapshot()`.

Verification
- Run `./run_tests` to run the test-suite, benchmarks, and see metrics/logs.
