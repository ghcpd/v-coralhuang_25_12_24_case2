from user_display.store import UserStore
from user_display.formatters.base import CompactFormatter, TableFormatter, JsonFormatter
from user_display.filters.base import NameFilter, EmailFilter, RoleFilter, StatusFilter, CompositeFilter
from user_display.plugins import plugin_manager
from user_display.metrics import metrics
from user_display.logging_utils import log_info

_store = UserStore()
_formatter = CompactFormatter()
_cached_users = None

def _load_if_needed(users):
    global _cached_users
    if _cached_users is not users:
        _store.load_users(users)
        _cached_users = users

def display_users(users, show_all=True, verbose=False, format='compact'):
    global _formatter
    if format == 'table':
        _formatter = TableFormatter()
    elif format == 'json':
        _formatter = JsonFormatter()
    else:
        _formatter = CompactFormatter()

    _load_if_needed(users)
    if verbose:
        log_info('display_users_called', user_count=len(users))
    return _formatter.format_users(_store.get_all_users(), show_all)

def get_user_by_id(users, uid):
    _load_if_needed(users)
    return _store.get_user_by_id(uid)

def filter_users(users, criteria):
    _load_if_needed(users)
    # For simplicity, use the store's filter, but to support plugins, perhaps extend
    # For now, assume criteria is dict, but to support plugins, maybe criteria can have 'plugin' key
    if 'plugin' in criteria:
        plugin_name = criteria.pop('plugin')
        filter_obj = plugin_manager.get_filter(plugin_name, **criteria)
        filtered = [u for u in _store.get_all_users() if filter_obj.matches(u)]
    else:
        filtered = _store.filter_users(criteria)
    return filtered

def export_users_to_string(users):
    _load_if_needed(users)
    # Similar to original, but use formatter
    formatter = TableFormatter()
    header = "EXPORT_BEGIN\n" + ("=" * 120) + "\n"
    body = formatter.format_users(_store.get_all_users(), show_all=False)
    footer = "\nEXPORT_END\n"
    return header + body + footer