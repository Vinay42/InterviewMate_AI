class AppException(Exception):
    status_code = 400

    def __init__(self, message="Application error", status_code=None):
        super().__init__(message)
        self.message = message
        if status_code is not None:
            self.status_code = status_code


class ValidationException(AppException):
    status_code = 422


class UnauthorizedException(AppException):
    status_code = 401


class NotFoundException(AppException):
    status_code = 404
