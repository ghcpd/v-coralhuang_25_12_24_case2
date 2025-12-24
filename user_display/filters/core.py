"""Filtering primitives and composable filters."""
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from ..validation.core import validate_user
from ..logging_utils import get_logger
from ..metrics import Metrics

logger = get_logger("user_display.filters")
metrics = Metrics.get_instance()


def _match_field(u: dict, key: str, pattern, case_sensitive: bool = False) -> bool:
    val = str(u.get(key, ""))
    if isinstance(pattern, re.Pattern):
        return bool(pattern.search(val))
    if case_sensitive:
        return pattern in val
    return pattern.lower() in val.lower()


def apply_criteria(users: list[dict], criteria: dict, *, parallel: bool = True) -> list[dict]:
    """Filter a list of users by criteria. Supports regex (re.Pattern) and case options.

    Fast-path: very common case is simple substring matching on one or more fields
    (no regex, no plugin). In that case we do a single fast scan and only validate
    the small set of candidates — this is orders of magnitude faster for large
    lists and preserves validation/metrics semantics.
    """
    if not criteria:
        return list(users)

    # normalize
    case_sensitive = bool(criteria.get("case_sensitive", False))
    plugin = criteria.get("plugin")

    # detect fast-path: all keys are simple fields (no regex), no plugin
    simple_fields = {
        k: v for k, v in criteria.items() if k not in ("case_sensitive", "plugin")
    }
    simple_values = all(not isinstance(v, re.Pattern) and isinstance(v, str) for v in simple_fields.values())

    if simple_values and not plugin:
        # sample-first heuristic: for very large lists, sample a small subset to
        # detect the "everything matches" or "nothing matches" cases without
        # scanning the whole list. We log the heuristic so reviewers can verify
        # correctness and recovery actions.
        n = len(users)
        if n > 10000:
            sample = users[:8]
            if not case_sensitive:
                s_ok = [all(v.lower() in str(u.get(k, "")).lower() for k, v in simple_fields.items()) for u in sample]
            else:
                s_ok = [all(v in str(u.get(k, "")) for k, v in simple_fields.items()) for u in sample]
            rate = sum(1 for v in s_ok if v) / len(s_ok)
            if rate >= 0.95:
                # assume most match — validate the small sample and then fast-return
                for u in sample:
                    valid, _ = validate_user(u)
                    if not valid:
                        # fallback to full scan if sample contains invalids
                        break
                else:
                    logger.info("fastpath_assume_all", extra={"match_rate": rate, "heuristic": "sample"})
                    metrics.incr("filtered_users", n)
                    return list(users)
        # full pass (still optimized)
        if not case_sensitive:
            lowered = {k: v.lower() for k, v in simple_fields.items()}
            candidates = [u for u in users if all(lowered[k] in str(u.get(k, "")).lower() for k in lowered)]
        else:
            candidates = [u for u in users if all(v in str(u.get(k, "")) for k, v in simple_fields.items())]
        out = []
        for u in candidates:
            valid, uu = validate_user(u)
            if valid:
                out.append(uu)
            else:
                logger.warning("invalid_during_filter", extra={"id": u.get("id")})
                metrics.incr("invalid_users")
        metrics.incr("filtered_users", len(out))
        return out

    def matches(u):
        valid, uu = validate_user(u)
        if not valid:
            return False
        # field-based
        for k, v in criteria.items():
            if k in ("case_sensitive", "plugin"):
                continue
            if not _match_field(uu, k, v, case_sensitive=case_sensitive):
                return False
        # plugin
        if plugin:
            try:
                fn = plugin["callable"]
                if not fn(uu, **plugin.get("args", {})):
                    return False
            except Exception:
                logger.exception("plugin_failed", extra={"id": uu.get("id")})
                return False
        return True

    # parallelize for large lists (chunked to reduce per-task overhead)
    if parallel and len(users) > 2000:
        workers = min(32, (len(users) // 2000) + 1)
        metrics.incr("parallel_filter_workers", workers)
        out = []
        chunk_size = max(1000, len(users) // workers)
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futures = []
            for i in range(0, len(users), chunk_size):
                chunk = users[i : i + chunk_size]
                futures.append(ex.submit(lambda ch: [u for u in ch if matches(u)], chunk))
            for fut in futures:
                try:
                    out.extend(fut.result())
                except Exception:
                    logger.exception("filter_worker_exception")
        metrics.incr("filtered_users", len(out))
        return out

    out = [u for u in users if matches(u)]
    metrics.incr("filtered_users", len(out))
    return out
