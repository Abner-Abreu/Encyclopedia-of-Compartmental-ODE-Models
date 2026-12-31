"""Unit tests for src.domain.models.param — Param domain entity.

Covers construction, immutability (frozen dataclass), and equality.
"""

from dataclasses import FrozenInstanceError

import pytest

from domain.models.param import Param

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_param():
    """Factory for Param entities with sensible defaults."""

    def _make_param(name="param_alpha_01"):
        return Param(name=name)

    return _make_param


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
def test_param_construction(name, expected_name):
    """Param stores its name as provided."""
    param = Param(name=name)
    assert param.name == expected_name


def test_param_uses_factory_defaults(make_param):
    """Factory produces a valid Param with default values."""
    param = make_param()
    assert param.name == "param_alpha_01"


# ---------------------------------------------------------------------------
# Immutability (frozen dataclass)
# ---------------------------------------------------------------------------


def test_param_is_frozen(make_param):
    """Param fields cannot be reassigned after construction."""
    param = make_param()
    with pytest.raises(FrozenInstanceError, match="cannot assign to field"):
        param.name = "new_name"


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_param_equality(make_param):
    """Params with identical fields are equal."""
    assert make_param() == make_param()


def test_param_inequality(make_param):
    """Params with different names are not equal."""
    assert make_param(name="param_01") != make_param(name="param_02")
