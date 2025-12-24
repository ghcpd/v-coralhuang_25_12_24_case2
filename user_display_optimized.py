"""Public compatibility layer — preserves original API but delegates to the optimized package.
All heavy logic lives in the `user_display` package modules.
"""
from typing import Any, Callable, Dict, List, Optional
from user_display import store, metrics, logger
from user_display.formatters import compact as fmt_compact
from user_display.formatters import table as fmt_table
from user_display.formatters import json_ as fmt_json
from user_display.validation.validator import sanitize_user
from user_display.filters import composite as filt_composite
from user_display import plugins

# small cache for list -> id map to make repeated lookups fast (keeps identity)
_list_id_cache: Dict[int, Dict[Any, Dict]] = {}


def _ensure_id_map(users: List[Dict]):
    key = id(users)
    if key not in _list_id_cache:
        _list_id_cache[key] = {u.get("id"): u for u in users if isinstance(u, dict) and u.get("id") is not None}
    return _list_id_cache[key]


def display_users(users, show_all=True, verbose=False, fmt: str = "compact"):
    """Preserves original signature + adds optional `fmt` (default 'compact')."""
    # allow passing store.snapshot() or plain list
    if fmt == "compact":
        return fmt_compact.format_users(users, show_all=show_all, verbose=verbose)
    if fmt == "table":
        return fmt_table.format_users(users, show_all=show_all, verbose=verbose)
    if fmt == "json":
        return fmt_json.format_users(users, show_all=show_all, verbose=verbose)
    raise ValueError("unknown format")


def get_user_by_id(users, uid):
    """Fast id lookup. Preserves API: takes a list of users and uid.

    Heuristics:
    - if list appears to be contiguous ascending ids (id == index+1), use O(1) index access
    - otherwise use cached id-map (built on first lookup)
    - store-based lookups use the store cache
    """
    # store-based lookup preferred for cache metrics
    try:
        if hasattr(users, "__class__") and users is store.all_users():
            return store.get_by_id(uid)
    except Exception:
        pass

    # fast-index heuristic for contiguous id sequences
    if isinstance(users, list) and 0 < uid <= len(users):
        try:
            cand = users[uid - 1]
            if isinstance(cand, dict) and cand.get("id") == uid:
                return cand
        except Exception:
            pass

    # fallback to cached id-map keyed by object id (O(n) on first call)
    idmap = _ensure_id_map(users)
    return idmap.get(uid)


def filter_users(users, criteria, **options):
    """Filter users using provided criteria dict.

    Supports case-insensitive via options['case_sensitive']=False (default),
    regex matching if options['regex']=True, and parallel workers via options['workers'].
    Also supports plugin filters registered with `user_display.plugins.register_filter` — pass options['plugin']=name.
    """
    # build predicate from criteria
    predicates = []
    case_sensitive = options.get("case_sensitive", False)
    use_regex = options.get("regex", False)
    workers = options.get("workers", 4)

    # plugin predicate
    plugin_name = options.get("plugin")
    if plugin_name:
        p = plugins.get_filter(plugin_name)
        if p:
            predicates.append(p)

    # criteria predicates
    criteria_items = list((criteria or {}).items())

    # fast-path: single-field exact match (common case) -> avoid predicate call overhead
    if len(criteria_items) == 1 and not use_regex and plugin_name is None:
        k, v = criteria_items[0]
        if k == "name":
            if case_sensitive:
                out = [u for u in users if v in (u.get("name") or "")]
            else:
                lv = v.lower()
                out = [u for u in users if lv in (u.get("name") or "").lower()]
            return out
        else:
            out = [u for u in users if u.get(k) == v]
            return out

    for k, v in criteria_items:
        if use_regex:
            import re
            pattern = re.compile(v)
            predicates.append(lambda u, k=k, pattern=pattern: bool(pattern.search(str(u.get(k, "")))))
        else:
            if k == "name":
                if case_sensitive:
                    predicates.append(lambda u, v=v: v in (u.get("name") or ""))
                else:
                    predicates.append(lambda u, v=v: v.lower() in (u.get("name") or "").lower())
            else:
                predicates.append(lambda u, k=k, v=v: (u.get(k) == v))

    if not predicates:
        return list(users)

    predicate = filt_composite.AND(*predicates)
    # use parallel filter implementation
    return filt_composite.parallel_filter(list(users), predicate, workers=workers)


def export_users_to_string(users):
    """Stable exporter that produces deterministic output and is safe for malformed users."""
    # reuse JSON formatter for safety and deterministic output
    return fmt_json.format_users(users, show_all=True)
