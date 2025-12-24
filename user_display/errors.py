class UserValidationError(Exception):
    """Raised when a user record fails validation and cannot be recovered."""


class CorruptedUserError(UserValidationError):
    pass
