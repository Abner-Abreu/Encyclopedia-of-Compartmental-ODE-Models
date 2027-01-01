"""Unit tests for src.domain.models.model_compartment — ModelCompartment domain entity.

Covers construction, immutability (frozen dataclass), and equality.
"""

from dataclasses import FrozenInstanceError

import pytest

from domain.models.model_compartment import ModelCompartment

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_model_compartment():
    """Factory for ModelCompartment entities with sensible defaults."""

    def _make_model_compartment(
        model="model_01",
        compartment="comp_01",
        expression="dC/dt = -k*C",
    ):
        return ModelCompartment(
            model=model,
            compartment=compartment,
            expression=expression,
        )

    return _make_model_compartment


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("model", "compartment", "expression"),
    [
        pytest.param(
            "model_01",
            "comp_01",
            "dC/dt = -k*C",
            id="standard",
        ),
        pytest.param(
            "model_alpha",
            "comp_beta",
            "dA/dt = -alpha*A",
            id="long_names",
        ),
    ],
)
def test_model_compartment_construction(model, compartment, expression):
    """ModelCompartment stores model, compartment, and expression as provided."""
    mc = ModelCompartment(model=model, compartment=compartment, expression=expression)
    assert mc.model == model
    assert mc.compartment == compartment
    assert mc.expression == expression


def test_model_compartment_uses_factory_defaults(make_model_compartment):
    """Factory produces a valid ModelCompartment with default values."""
    mc = make_model_compartment()
    assert mc.model == "model_01"
    assert mc.compartment == "comp_01"
    assert mc.expression == "dC/dt = -k*C"


# ---------------------------------------------------------------------------
# Immutability (frozen dataclass)
# ---------------------------------------------------------------------------


def test_model_compartment_is_frozen(make_model_compartment):
    """ModelCompartment fields cannot be reassigned after construction."""
    mc = make_model_compartment()
    with pytest.raises(FrozenInstanceError, match="cannot assign to field"):
        mc.expression = "new_expr"


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_model_compartment_equality(make_model_compartment):
    """ModelCompartments with identical fields are equal."""
    assert make_model_compartment() == make_model_compartment()


def test_model_compartment_inequality(make_model_compartment):
    """ModelCompartments with different expressions are not equal."""
    assert make_model_compartment(expression="expr_a") != make_model_compartment(
        expression="expr_b"
    )
