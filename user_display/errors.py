class UserDisplayError(Exception):
    pass

class ValidationError(UserDisplayError):
    pass

class FilterError(UserDisplayError):
    pass

class FormatterError(UserDisplayError):
    pass