"""Unit tests for src.application.dtos.param_dto — ParamDto.

Covers construction, inheritance from BaseDto, and equality.
"""

import pytest

from application.dtos.param_dto import ParamDto

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_param_dto():
    """Factory for ParamDto with sensible defaults."""

    def _make_param_dto(name="param_01"):
        return ParamDto(name=name)

    return _make_param_dto


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "expected_name"),
    [
        pytest.param("param_01", "param_01", id="short_name"),
        pytest.param("parameter_alpha_01", "parameter_alpha_01", id="long_name"),
    ],
)
def test_param_dto_construction(name, expected_name):
    """ParamDto stores its name as provided."""
    dto = ParamDto(name=name)
    assert dto.name == expected_name


def test_param_dto_uses_factory_defaults(make_param_dto):
    """Factory produces a valid ParamDto with default values."""
    dto = make_param_dto()
    assert dto.name == "param_01"


def test_param_dto_is_base_dto():
    """ParamDto is a subclass of BaseDto."""
    from application.dtos.base_dto import BaseDto

    assert issubclass(ParamDto, BaseDto)


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_param_dto_equality(make_param_dto):
    """ParamDto instances with identical fields are equal."""
    assert make_param_dto() == make_param_dto()


def test_param_dto_inequality(make_param_dto):
    """ParamDto instances with different names are not equal."""
    assert make_param_dto(name="a") != make_param_dto(name="b")
