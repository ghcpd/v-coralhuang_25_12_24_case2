#!/usr/bin/env python
"""Quick test of metrics and logging."""

from user_display_optimized import display_users, get_user_by_id, filter_users, sample_users
from user_display import get_logger, get_metrics

# Clear state
get_logger().clear()
get_metrics().reset()

# Use the functions
users = sample_users[:20]
display_users(users[:5])
user = get_user_by_id(users, 1)  # Cache miss
user = get_user_by_id(users, 1)  # Cache hit
filtered = filter_users(users, {"role": "Admin"})

# Check metrics
metrics = get_metrics()
snapshot = metrics.snapshot()
print("=== METRICS ===")
print(f"Cache Hits: {snapshot.cache_hits}")
print(f"Cache Misses: {snapshot.cache_misses}")
print(f"Users Filtered: {snapshot.filtered_users}")
print(f"Users Processed: {snapshot.total_users_processed}")

# Check logs
logger = get_logger()
logs = logger.get_logs()
print(f"\n=== LOGS ({len(logs)} entries) ===")
for log in logs[:3]:
    print(f"  Type: {log['error_type']}, User: {log.get('user_id')}, Action: {log.get('recovery_action')}")
if len(logs) > 3:
    print(f"  ... and {len(logs) - 3} more")

print("\n=== SUCCESS ===")
