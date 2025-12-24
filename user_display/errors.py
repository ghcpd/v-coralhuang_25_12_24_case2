"""
Custom exceptions for user display module.
"""


class UserDisplayError(Exception):
    """Base exception for user display module."""
    pass


class ValidationError(UserDisplayError):
    """Raised when user validation fails."""
    pass


class CorruptedUserError(ValidationError):
    """Raised when user data is corrupted or unrecoverable."""
    pass


class FilterError(UserDisplayError):
    """Raised when filter operation fails."""
    pass


class FormatterError(UserDisplayError):
    """Raised when formatting operation fails."""
    pass
