#!/usr/bin/env python3
"""Run tests, benchmarks, and print metrics/logs summary."""
import sys
import subprocess
import json

res = subprocess.run([sys.executable, "-m", "pytest", "-q"], check=False)
if res.returncode != 0:
    print("Tests failed.")
    sys.exit(res.returncode)

# Import metrics and logs
from user_display import metrics, collected_logs

print("\n--- Metrics Snapshot ---")
print(json.dumps(metrics.snapshot(), indent=2))

print("\n--- Sample Logs (last 10) ---")
for e in collected_logs[-10:]:
    print(e)

print("\nAll done.")
sys.exit(0)
