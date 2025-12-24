from user_display import register_filter, unregister_filter
from user_display.filters.base import Filter
from user_display_optimized import filter_users


class AlwaysPass(Filter):
    def matches(self, user):
        return True


def test_register_plugin_and_use(sample_users):
    register_filter("always", AlwaysPass())
    res = filter_users(sample_users, {}, workers=2)
    # plugin doesn't filter out, so all users remain
    assert len(res) == len(sample_users)
    unregister_filter("always")
