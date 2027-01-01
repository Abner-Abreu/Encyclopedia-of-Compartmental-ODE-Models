"""Unit tests for src.domain.models.situation — Situation domain entity.

Covers construction, optional description default, immutability, and equality.
"""

from dataclasses import FrozenInstanceError

import pytest

from domain.models.situation import Situation

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_situation():
    """Factory for Situation entities with sensible defaults."""

    def _make_situation(name="sit_alpha_01", description="A test situation"):
        return Situation(name=name, description=description)

    return _make_situation


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "description"),
    [
        pytest.param("sit_01", "A situation", id="with_description"),
        pytest.param("sit_02", None, id="no_description"),
    ],
)
def test_situation_construction(name, description):
    """Situation stores name and optional description as provided."""
    situation = Situation(name=name, description=description)
    assert situation.name == name
    assert situation.description == description


def test_situation_uses_factory_defaults(make_situation):
    """Factory produces a valid Situation with default values."""
    situation = make_situation()
    assert situation.name == "sit_alpha_01"
    assert situation.description == "A test situation"


def test_situation_description_defaults_to_none():
    """Situation.description defaults to None when not provided."""
    situation = Situation(name="sit_01")
    assert situation.description is None


# ---------------------------------------------------------------------------
# Immutability (frozen dataclass)
# ---------------------------------------------------------------------------


def test_situation_is_frozen(make_situation):
    """Situation fields cannot be reassigned after construction."""
    situation = make_situation()
    with pytest.raises(FrozenInstanceError, match="cannot assign to field"):
        situation.name = "new_name"


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_situation_equality(make_situation):
    """Situations with identical fields are equal."""
    assert make_situation() == make_situation()


def test_situation_inequality(make_situation):
    """Situations with different names are not equal."""
    assert make_situation(name="sit_01") != make_situation(name="sit_02")
