"""Custom exceptions for the CLI layer.

Provides a hierarchy of exceptions with associated error codes
that map to CLI exit codes. All exceptions carry a human-readable
message and an optional verbose detail for debugging.
"""

from typing import Optional


class CLIError(Exception):
    """Base exception for CLI errors.

    Attributes:
        message: Human-readable error message.
        error_code: Machine-readable error code (e.g., "CLI_ERROR").
        verbose_detail: Optional detailed information for debugging.
    """

    error_code: str = "CLI_ERROR"

    def __init__(
        self,
        message: str,
        error_code: Optional[str] = None,
        verbose_detail: Optional[str] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.error_code = error_code or self.error_code
        self.verbose_detail = verbose_detail


class ValidationError(CLIError):
    """Raised when input validation fails.

    Exit code: 2
    """

    error_code: str = "VALIDATION_ERROR"


class NotFoundError(CLIError):
    """Raised when a requested resource is not found.

    Exit code: 3
    """

    error_code: str = "NOT_FOUND"


class ServiceError(CLIError):
    """Raised when the underlying service layer fails.

    Exit code: 1
    """

    error_code: str = "SERVICE_ERROR"


class DatabaseError(CLIError):
    """Raised when database operations fail.

    Exit code: 1
    """

    error_code: str = "DATABASE_ERROR"


class ImportError(CLIError):
    """Raised when JSON import fails.

    Exit code: 1
    """

    error_code: str = "IMPORT_ERROR"


class ExportError(CLIError):
    """Raised when JSON export fails.

    Exit code: 1
    """

    error_code: str = "EXPORT_ERROR"
