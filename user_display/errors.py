class ValidationError(Exception):
    """Raised when a user record fails validation irreparably."""


class FormatError(Exception):
    """Raised when formatting fails for a user."""
