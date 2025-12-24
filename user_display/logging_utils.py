import logging
import json

logger = logging.getLogger('user_display')
logger.setLevel(logging.INFO)

# Create console handler
handler = logging.StreamHandler()
handler.setLevel(logging.INFO)

# Create formatter
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)

# Add handler to logger
logger.addHandler(handler)

def log_error(error_type, user_id=None, recovery_action=None, **kwargs):
    message = {
        'error_type': error_type,
        'user_id': user_id,
        'recovery_action': recovery_action,
        **kwargs
    }
    logger.error(json.dumps(message))

def log_warning(warning_type, user_id=None, **kwargs):
    message = {
        'warning_type': warning_type,
        'user_id': user_id,
        **kwargs
    }
    logger.warning(json.dumps(message))

def log_info(info_type, **kwargs):
    message = {
        'info_type': info_type,
        **kwargs
    }
    logger.info(json.dumps(message))