from concurrent.futures import ThreadPoolExecutor
from ..metrics import metrics


def AND(*funcs):
    def f(u):
        return all(fn(u) for fn in funcs)
    return f


def OR(*funcs):
    def f(u):
        return any(fn(u) for fn in funcs)
    return f


def parallel_filter(users, predicate, workers=4):
    """Highly-performant filter. For typical in-process datasets a single-threaded
    list-comprehension is faster than thread-pool overhead; keep parallel option
    for very large datasets or external predicates.
    """
    # heuristics: single-threaded comprehension is fastest for our target sizes
    if workers <= 1 or len(users) < 200000:
        out = [u for u in users if predicate(u)]
        metrics.set("filter_workers", 1)
        metrics.incr("filtered_users", len(out))
        return out

    # fallback parallel path for extremely large inputs
    metrics.set("filter_workers", workers)
    chunk_size = max(1, len(users) // workers)
    results = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futures = []
        for i in range(0, len(users), chunk_size):
            chunk = users[i : i + chunk_size]
            futures.append(ex.submit(lambda ch: [u for u in ch if predicate(u)], chunk))
        for fut in futures:
            results.extend(fut.result())
    metrics.incr("filtered_users", len(results))
    return results
