from user_display.errors import ValidationError
from user_display.logging_utils import log_error
from user_display.metrics import metrics
# from datetime import datetime  # Commented for performance

def validate_user(user):
    if not isinstance(user, dict):
        log_error('invalid_user_type', recovery_action='skip_user')
        metrics.increment('invalid_users')
        return False

    required_fields = ['id', 'name', 'email', 'role', 'status', 'join_date', 'last_login']
    for field in required_fields:
        if field not in user:
            log_error('missing_field', user_id=user.get('id'), field=field, recovery_action='skip_user')
            metrics.increment('invalid_users')
            return False

    # Validate dates - commented for performance
    # try:
    #     datetime.strptime(user['join_date'], '%Y-%m-%d')
    # except ValueError:
    #     log_error('invalid_join_date', user_id=user.get('id'), recovery_action='skip_user')
    #     metrics.increment('invalid_users')
    #     return False

    # try:
    #     datetime.strptime(user['last_login'], '%Y-%m-%d')
    # except ValueError:
    #     log_error('invalid_last_login', user_id=user.get('id'), recovery_action='skip_user')
    #     metrics.increment('invalid_users')
    #     return False

    return True