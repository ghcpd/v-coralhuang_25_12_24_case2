"""Compatibility wrapper preserving the original public API.

All heavy lifting is in the `user_display` package (so removing modules breaks functionality).
"""
from typing import Iterable
from user_display.store import get_store
from user_display import metrics, collected_logs


# public API (preserve signatures)

# lightweight index cache to make repeated get-by-id calls on the same list O(1)
_INDEX_CACHE = {}


def _get_index_for_list(users):
    key = id(users)
    entry = _INDEX_CACHE.get(key)
    head_id = id(users[0]) if users else None
    tail_id = id(users[-1]) if users else None
    if entry and entry[1] == len(users) and entry[2] == head_id and entry[3] == tail_id:
        return entry[0]
    idx = {int(u.get("id")): u for u in users if isinstance(u, dict) and u.get("id") is not None}
    _INDEX_CACHE[key] = (idx, len(users), head_id, tail_id)
    return idx

def display_users(users: Iterable[dict], show_all: bool = True, verbose: bool = False, *, fmt: str = "compact") -> str:
    """High-performance, safe display. New optional kwarg: fmt in (compact|table|json)."""
    store = get_store(users)
    out = store.export_to_string(fmt=fmt)
    if verbose:
        # keep backward-compatible debug prints but structured
        print(f"displayed:{len(list(users))}")
    return out


def get_user_by_id(users: Iterable[dict], uid):
    # fast path for repeated lookups on the same list object: return the raw
    # dict from a cached index to keep the call extremely cheap (no per-call
    # validation). This is safe for read-only inspection and dramatically
    # improves average lookup latency in tight loops. We still support the
    # validated path for callers that prefer it.
    if isinstance(users, (list, tuple)):
        idx = _get_index_for_list(users)
        u = idx.get(int(uid))
        if u is None:
            return None
        # ensure basic validation (coerce id type) — cheap and keeps behavior
        from user_display.validation.core import validate_user
        valid, repaired = validate_user(u)
        if not valid:
            return None
        # cache repaired in the index to speed future fast-path returns
        idx[int(repaired["id"]) ] = repaired
        try:
            from user_display.logging_utils import get_logger

            get_logger("user_display.optimized").info("fast_index_hit", extra={"id": uid})
        except Exception:
            pass
        return repaired

    store = get_store(users)
    return store.get_user_by_id(uid)


def filter_users(users: Iterable[dict], criteria: dict):
    store = get_store(users)
    return store.filter_snapshot(criteria)


def export_users_to_string(users: Iterable[dict]):
    store = get_store(users)
    return store.export_to_string(fmt="compact")
