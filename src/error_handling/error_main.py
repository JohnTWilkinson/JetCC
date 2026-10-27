class AppError(Exception):
    def __init__(self, message):
        super().__init__(message)
        self.message = message

# No input or incorrect input into a field(logic error as well)
class WrongFieldError(AppError):
    pass

# wrong password, wrong username and so on
class ValidationError(AppError):
    pass

# it already exists in the database
class DuplicateError(AppError):
    pass