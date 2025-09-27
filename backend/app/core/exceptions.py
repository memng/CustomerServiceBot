from __future__ import annotations


class CustomException(Exception):
    """Base custom exception with HTTP semantics."""

    def __init__(self, detail: str, status_code: int = 400, error_code: str | None = None):
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code
        self.error_code = error_code or "GENERAL_ERROR"


class AuthenticationError(CustomException):
    def __init__(self, detail: str = "Authentication failed"):
        super().__init__(detail, 401, "AUTH_ERROR")


class AuthorizationError(CustomException):
    def __init__(self, detail: str = "Access denied"):
        super().__init__(detail, 403, "ACCESS_DENIED")


class ValidationError(CustomException):
    def __init__(self, detail: str = "Validation failed"):
        super().__init__(detail, 422, "VALIDATION_ERROR")


class NotFoundError(CustomException):
    def __init__(self, detail: str = "Resource not found"):
        super().__init__(detail, 404, "NOT_FOUND")


class BusinessError(CustomException):
    def __init__(self, detail: str, error_code: str = "BUSINESS_ERROR"):
        super().__init__(detail, 400, error_code)

