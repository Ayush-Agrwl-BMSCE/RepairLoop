"""Domain errors mapped to HTTP responses in `app.main`."""


class AppError(Exception):
    """Base class for expected API errors."""

    status_code = 400

    def __init__(self, detail: str):
        super().__init__(detail)
        self.detail = detail


class NotFoundError(AppError):
    status_code = 404


class ConflictError(AppError):
    status_code = 409


class InvalidReferenceError(AppError):
    status_code = 400
