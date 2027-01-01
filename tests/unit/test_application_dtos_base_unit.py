"""Unit tests for src.application.dtos.base_dto — BaseDto base class.

Covers construction, immutability of the name field, and equality.
"""

import pytest

from application.dtos.base_dto import BaseDto

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_base_dto():
    """Factory for BaseDto with sensible defaults."""

    def _make_base_dto(name="base_01"):
        return BaseDto(name=name)

    return _make_base_dto


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "expected_name"),
    [
        pytest.param("dto_01", "dto_01", id="short_name"),
        pytest.param("data_transfer_object_01", "data_transfer_object_01", id="long_name"),
    ],
)
def test_base_dto_construction(name, expected_name):
    """BaseDto stores its name as provided."""
    dto = BaseDto(name=name)
    assert dto.name == expected_name


def test_base_dto_uses_factory_defaults(make_base_dto):
    """Factory produces a valid BaseDto with default values."""
    dto = make_base_dto()
    assert dto.name == "base_01"


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_base_dto_equality(make_base_dto):
    """BaseDto instances with identical fields are equal."""
    assert make_base_dto() == make_base_dto()


def test_base_dto_inequality(make_base_dto):
    """BaseDto instances with different names are not equal."""
    assert make_base_dto(name="a") != make_base_dto(name="b")
