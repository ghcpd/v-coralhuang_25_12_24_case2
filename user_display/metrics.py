from collections import defaultdict
import threading

class Metrics:
    def __init__(self):
        self._lock = threading.Lock()
        self._data = defaultdict(int)

    def increment(self, key):
        with self._lock:
            self._data[key] += 1

    def set(self, key, value):
        with self._lock:
            self._data[key] = value

    def get(self, key):
        with self._lock:
            return self._data[key]

    def snapshot(self):
        with self._lock:
            return dict(self._data)

metrics = Metrics()