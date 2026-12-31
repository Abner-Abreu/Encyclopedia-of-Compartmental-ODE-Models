"""Unit tests for src.domain.errors — domain exception taxonomy.

Covers construction, default error codes, inheritance hierarchy, and
the ``errors`` collection on :class:`~domain.errors.ValidationError`.
"""

from domain.errors import (
    DomainError,
    DuplicateError,
    NotFoundError,
    ValidationError,
)

# ---------------------------------------------------------------------------
# DomainError base class
# ---------------------------------------------------------------------------


def test_domain_error_default_error_code():
    """DomainError defaults error_code to DOMAIN_ERROR."""
    exc = DomainError("something went wrong")
    assert exc.message == "something went wrong"
    assert exc.error_code == "DOMAIN_ERROR"
    assert exc.verbose_detail is None


def test_domain_error_custom_error_code_and_verbose():
    """DomainError accepts custom error_code and verbose_detail."""
    exc = DomainError(
        "boom",
        error_code="CUSTOM_ERROR",
        verbose_detail="detailed debug info",
    )
    assert exc.error_code == "CUSTOM_ERROR"
    assert exc.verbose_detail == "detailed debug info"


def test_domain_error_is_exception():
    """DomainError is a subclass of Exception."""
    exc = DomainError("msg")
    assert isinstance(exc, Exception)
    assert str(exc) == "msg"


# ---------------------------------------------------------------------------
# NotFoundError
# ---------------------------------------------------------------------------


def test_not_found_error_default_code():
    """NotFoundError defaults error_code to NOT_FOUND."""
    exc = NotFoundError("widget not found")
    assert exc.error_code == "NOT_FOUND"
    assert exc.message == "widget not found"


def test_not_found_error_is_domain_error():
    """NotFoundError inherits from DomainError."""
    exc = NotFoundError("x")
    assert isinstance(exc, DomainError)


# ---------------------------------------------------------------------------
# DuplicateError
# ---------------------------------------------------------------------------


def test_duplicate_error_default_code():
    """DuplicateError defaults error_code to DUPLICATE."""
    exc = DuplicateError("widget already exists")
    assert exc.error_code == "DUPLICATE"
    assert exc.message == "widget already exists"


def test_duplicate_error_is_domain_error():
    """DuplicateError inherits from DomainError."""
    exc = DuplicateError("x")
    assert isinstance(exc, DomainError)


# ---------------------------------------------------------------------------
# ValidationError
# ---------------------------------------------------------------------------


def test_validation_error_default_code():
    """ValidationError defaults error_code to VALIDATION_ERROR."""
    exc = ValidationError("bad input")
    assert exc.error_code == "VALIDATION_ERROR"
    assert exc.message == "bad input"


def test_validation_error_errors_defaults_to_empty_list():
    """ValidationError.errors defaults to an empty list."""
    exc = ValidationError("bad input")
    assert exc.errors == []


def test_validation_error_errors_accepts_list():
    """ValidationError.errors accepts a list of child ValidationErrors."""
    child = ValidationError("child problem", error_code="CHILD_ERROR")
    exc = ValidationError("parent problem", errors=[child])
    assert exc.errors == [child]
    assert exc.errors[0].error_code == "CHILD_ERROR"


def test_validation_error_inherits_domain_error():
    """ValidationError inherits from DomainError."""
    exc = ValidationError("x")
    assert isinstance(exc, DomainError)
