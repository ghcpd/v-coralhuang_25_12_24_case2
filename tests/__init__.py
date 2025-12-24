"""
Test runner for user_display module.
Provides comprehensive test execution and metrics reporting.
"""

import sys
import subprocess
from pathlib import Path
from user_display import get_logger, get_metrics


def run_tests():
    """Run all tests and report results."""
    print("=" * 70)
    print("USER DISPLAY MODULE - TEST SUITE")
    print("=" * 70)

    # Get workspace root
    test_dir = Path(__file__).parent
    workspace_root = test_dir.parent

    # Run pytest
    print("\nRunning tests with pytest...")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", str(test_dir), "-v", "--tb=short"],
        cwd=str(workspace_root),
    )

    print("\n" + "=" * 70)
    print("METRICS SUMMARY")
    print("=" * 70)

    metrics = get_metrics()
    snapshot = metrics.snapshot()

    print(f"Cache Hits: {snapshot.cache_hits}")
    print(f"Cache Misses: {snapshot.cache_misses}")
    print(f"Invalid Users Encountered: {snapshot.invalid_users}")
    print(f"Users Filtered: {snapshot.filtered_users}")
    print(f"Total Users Processed: {snapshot.total_users_processed}")
    print(f"Validation Errors: {snapshot.validation_errors}")
    print(f"Recovery Actions: {snapshot.recovery_count}")

    logger = get_logger()
    logs = logger.get_logs()

    print("\n" + "=" * 70)
    print("LOGS SUMMARY")
    print("=" * 70)
    if logs:
        print(f"Total log entries: {len(logs)}")
        # Group by error type
        error_types = {}
        for log in logs:
            etype = log["error_type"]
            error_types[etype] = error_types.get(etype, 0) + 1

        print("\nLog entries by type:")
        for etype, count in sorted(error_types.items()):
            print(f"  {etype}: {count}")
    else:
        print("No logs recorded")

    print("\n" + "=" * 70)

    return result.returncode


if __name__ == "__main__":
    sys.exit(run_tests())
