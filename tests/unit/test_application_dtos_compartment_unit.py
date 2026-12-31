"""Unit tests for src.application.dtos.compartment_dto — CompartmentDto.

Covers construction with expression, inheritance from BaseDto,
and equality.
"""

import pytest

from application.dtos.compartment_dto import CompartmentDto

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_compartment_dto():
    """Factory for CompartmentDto with sensible defaults."""

    def _make_compartment_dto(name="comp_01", expression="dC/dt = -k*C"):
        return CompartmentDto(name=name, expression=expression)

    return _make_compartment_dto


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "expression"),
    [
        pytest.param("comp_01", "dC/dt = -k*C", id="standard"),
        pytest.param("comp_alpha", "dA/dt = -alpha*A", id="long_expression"),
    ],
)
def test_compartment_dto_construction(name, expression):
    """CompartmentDto stores name and expression as provided."""
    dto = CompartmentDto(name=name, expression=expression)
    assert dto.name == name
    assert dto.expression == expression


def test_compartment_dto_uses_factory_defaults(make_compartment_dto):
    """Factory produces a valid CompartmentDto with default values."""
    dto = make_compartment_dto()
    assert dto.name == "comp_01"
    assert dto.expression == "dC/dt = -k*C"


def test_compartment_dto_is_base_dto():
    """CompartmentDto is a subclass of BaseDto."""
    from application.dtos.base_dto import BaseDto

    assert issubclass(CompartmentDto, BaseDto)


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_compartment_dto_equality(make_compartment_dto):
    """CompartmentDto instances with identical fields are equal."""
    assert make_compartment_dto() == make_compartment_dto()


def test_compartment_dto_inequality(make_compartment_dto):
    """CompartmentDto instances with different expressions are not equal."""
    assert make_compartment_dto(expression="expr_a") != make_compartment_dto(expression="expr_b")
