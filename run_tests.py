#!/usr/bin/env python3
import unittest
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from user_display.metrics import metrics
from user_display.logging_utils import logger
import logging

# Capture logs
logs = []
class LogCapture(logging.Handler):
    def emit(self, record):
        logs.append(self.format(record))

handler = LogCapture()
logger.addHandler(handler)

# Run tests
loader = unittest.TestLoader()
suite = unittest.TestSuite()

# Add test modules
test_modules = ['tests.test_api', 'tests.test_formatting', 'tests.test_filtering', 'tests.test_validation', 'tests.test_concurrency', 'tests.test_performance']
for mod in test_modules:
    try:
        suite.addTests(loader.loadTestsFromName(mod))
    except Exception as e:
        print(f"Failed to load {mod}: {e}")

runner = unittest.TextTestRunner(verbosity=2)
result = runner.run(suite)

# Print metrics
print("\nMetrics:")
print(metrics.snapshot())

# Print logs summary
print("\nLogs:")
for log in logs[-10:]:  # Last 10 logs
    print(log)

sys.exit(0 if result.wasSuccessful() else 1)