"""Custom exception classes for the application."""


class AppException(Exception):
    """Base exception for all application errors."""

    def __init__(self, message: str, code: str = "APP_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class ValidationException(AppException):
    """Raised when input validation fails."""

    def __init__(self, message: str):
        super().__init__(message, "VALIDATION_ERROR")


class NotFoundException(AppException):
    """Raised when a requested resource is not found."""

    def __init__(self, message: str):
        super().__init__(message, "NOT_FOUND")


class DatabaseException(AppException):
    """Raised when database operations fail."""

    def __init__(self, message: str):
        super().__init__(message, "DATABASE_ERROR")


class ExternalAPIException(AppException):
    """Raised when external API calls fail."""

    def __init__(self, message: str, service: str = "UNKNOWN"):
        self.service = service
        super().__init__(f"{service}: {message}", "EXTERNAL_API_ERROR")


class GuardrailException(AppException):
    """Raised when guardrail checks detect unsafe content."""

    def __init__(self, message: str, reason: str = "UNSAFE_CONTENT"):
        self.reason = reason
        super().__init__(message, "GUARDRAIL_VIOLATION")
