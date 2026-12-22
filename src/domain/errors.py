"""Domain layer exceptions.

Defines the domain error taxonomy so that the application and
presentation layers can distinguish between "not found", "duplicate",
and "validation" failures instead of relying on generic ``ValueError``.
"""


class DomainError(Exception):
    """Base exception for all domain-layer errors."""

    error_code: str = "DOMAIN_ERROR"

    def __init__(
        self,
        message: str,
        error_code: str | None = None,
        verbose_detail: str | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.error_code = error_code or self.error_code
        self.verbose_detail = verbose_detail


class NotFoundError(DomainError):
    """Raised when a requested domain resource does not exist."""

    error_code: str = "NOT_FOUND"


class DuplicateError(DomainError):
    """Raised when creating a domain resource that already exists."""

    error_code: str = "DUPLICATE"


class ValidationError(DomainError):
    """Raised when domain input fails validation.

    Attributes:
        errors: The individual validation problems collected during
            validation. Each element is itself a :class:`ValidationError`
            describing a single field/problem.
    """

    error_code: str = "VALIDATION_ERROR"

    def __init__(
        self,
        message: str,
        errors: list[ValidationError] | None = None,
        error_code: str | None = None,
        verbose_detail: str | None = None,
    ) -> None:
        super().__init__(message, error_code=error_code, verbose_detail=verbose_detail)
        self.errors = errors or []
