"""Unit tests for src.domain.models.compartment — Compartment domain entity.

Covers construction and immutability (frozen dataclass).
"""

from dataclasses import FrozenInstanceError

import pytest

from domain.models.compartment import Compartment

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_compartment():
    """Factory for Compartment entities with sensible defaults."""

    def _make_compartment(name="comp_alpha_01"):
        return Compartment(name=name)

    return _make_compartment


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "expected_name"),
    [
        pytest.param("comp_01", "comp_01", id="short_name"),
        pytest.param("compartment_alpha_01", "compartment_alpha_01", id="long_name"),
    ],
)
def test_compartment_construction(name, expected_name):
    """Compartment stores its name as provided."""
    compartment = Compartment(name=name)
    assert compartment.name == expected_name


def test_compartment_uses_factory_defaults(make_compartment):
    """Factory produces a valid Compartment with default values."""
    compartment = make_compartment()
    assert compartment.name == "comp_alpha_01"


# ---------------------------------------------------------------------------
# Immutability (frozen dataclass)
# ---------------------------------------------------------------------------


def test_compartment_is_frozen(make_compartment):
    """Compartment fields cannot be reassigned after construction."""
    compartment = make_compartment()
    with pytest.raises(FrozenInstanceError, match="cannot assign to field"):
        compartment.name = "new_name"


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_compartment_equality(make_compartment):
    """Compartments with identical fields are equal."""
    assert make_compartment() == make_compartment()


def test_compartment_inequality(make_compartment):
    """Compartments with different names are not equal."""
    assert make_compartment(name="comp_01") != make_compartment(name="comp_02")
