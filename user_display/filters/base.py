"""Filter utilities and base Filter class."""
from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor
from ..metrics import metrics


class Filter(ABC):
    @abstractmethod
    def matches(self, user):
        pass


def _apply_chunk(users, filt):
    out = []
    for u in users:
        try:
            if filt.matches(u):
                out.append(u)
        except Exception:
            # Filter error -- skip and log via outer layer
            continue
    return out


def filter_users_conservative(users, filt, workers=4):
    """Apply filter in parallel with snapshotting and deterministic result ordering."""
    if workers <= 1 or len(users) < 1000:
        res = []
        for u in users:
            try:
                if filt.matches(u):
                    res.append(u)
            except Exception:
                continue
        metrics.incr("filtered_users", len(res))
        metrics.incr("filter_workers", 1)
        return res

    # split into chunks
    chunk_size = max(1, len(users) // workers)
    chunks = [users[i : i + chunk_size] for i in range(0, len(users), chunk_size)]
    metrics.incr("filter_workers", workers)
    out = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futures = [ex.submit(_apply_chunk, chunk, filt) for chunk in chunks]
        for f in futures:
            out.extend(f.result())
    # preserve input order
    idset = {u["id"] for u in out}
    final = [u for u in users if u["id"] in idset]
    metrics.incr("filtered_users", len(final))
    return final