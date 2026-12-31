"""Unit tests for src.domain.models.model_param — ModelParam domain entity.

Covers construction, optional bounds defaults, immutability, and equality.
"""

from dataclasses import FrozenInstanceError

import pytest

from domain.models.model_param import ModelParam

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_model_param():
    """Factory for ModelParam entities with sensible defaults."""

    def _make_model_param(
        model="model_01",
        param="param_01",
        linear=True,
        meaning="rate constant",
        symbol="k",
        min_value=None,
        max_value=None,
    ):
        return ModelParam(
            model=model,
            param=param,
            linear=linear,
            meaning=meaning,
            symbol=symbol,
            min_value=min_value,
            max_value=max_value,
        )

    return _make_model_param


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("model", "param", "linear", "meaning", "symbol", "min_value", "max_value"),
    [
        pytest.param(
            "model_01",
            "param_01",
            True,
            "rate constant",
            "k",
            0.0,
            100.0,
            id="with_bounds",
        ),
        pytest.param(
            "model_02",
            "param_02",
            False,
            "gain",
            "g",
            None,
            None,
            id="without_bounds",
        ),
    ],
)
def test_model_param_construction(model, param, linear, meaning, symbol, min_value, max_value):
    """ModelParam stores all fields as provided."""
    mp = ModelParam(
        model=model,
        param=param,
        linear=linear,
        meaning=meaning,
        symbol=symbol,
        min_value=min_value,
        max_value=max_value,
    )
    assert mp.model == model
    assert mp.param == param
    assert mp.linear is linear
    assert mp.meaning == meaning
    assert mp.symbol == symbol
    assert mp.min_value == min_value
    assert mp.max_value == max_value


def test_model_param_uses_factory_defaults(make_model_param):
    """Factory produces a valid ModelParam with default values."""
    mp = make_model_param()
    assert mp.model == "model_01"
    assert mp.param == "param_01"
    assert mp.linear is True
    assert mp.meaning == "rate constant"
    assert mp.symbol == "k"
    assert mp.min_value is None
    assert mp.max_value is None


def test_model_param_bounds_default_to_none():
    """ModelParam.min_value and max_value default to None."""
    mp = ModelParam(model="m", param="p", linear=True, meaning="m", symbol="s")
    assert mp.min_value is None
    assert mp.max_value is None


# ---------------------------------------------------------------------------
# Immutability (frozen dataclass)
# ---------------------------------------------------------------------------


def test_model_param_is_frozen(make_model_param):
    """ModelParam fields cannot be reassigned after construction."""
    mp = make_model_param()
    with pytest.raises(FrozenInstanceError, match="cannot assign to field"):
        mp.linear = False


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_model_param_equality(make_model_param):
    """ModelParams with identical fields are equal."""
    assert make_model_param() == make_model_param()


def test_model_param_inequality(make_model_param):
    """ModelParams with different symbols are not equal."""
    assert make_model_param(symbol="k") != make_model_param(symbol="lambda")
