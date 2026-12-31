"""Unit tests for src.application.dtos.param_info_dto — ParamInfoDto.

Covers construction with linear/symbol/meaning/bounds, inheritance from
ParamDto, and equality.
"""

import pytest

from application.dtos.param_info_dto import ParamInfoDto

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_param_info_dto():
    """Factory for ParamInfoDto with sensible defaults."""

    def _make_param_info_dto(
        name="param_01",
        linear=True,
        symbol="k",
        meaning="rate constant",
        min_value=None,
        max_value=None,
    ):
        return ParamInfoDto(
            name=name,
            linear=linear,
            symbol=symbol,
            meaning=meaning,
            min_value=min_value,
            max_value=max_value,
        )

    return _make_param_info_dto


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "linear", "symbol", "meaning", "min_value", "max_value"),
    [
        pytest.param(
            "param_01",
            True,
            "k",
            "rate constant",
            0.0,
            100.0,
            id="with_bounds",
        ),
        pytest.param(
            "param_02",
            False,
            "g",
            "gain",
            None,
            None,
            id="without_bounds",
        ),
    ],
)
def test_param_info_dto_construction(name, linear, symbol, meaning, min_value, max_value):
    """ParamInfoDto stores all fields as provided."""
    dto = ParamInfoDto(
        name=name,
        linear=linear,
        symbol=symbol,
        meaning=meaning,
        min_value=min_value,
        max_value=max_value,
    )
    assert dto.name == name
    assert dto.linear is linear
    assert dto.symbol == symbol
    assert dto.meaning == meaning
    assert dto.min_value == min_value
    assert dto.max_value == max_value


def test_param_info_dto_uses_factory_defaults(make_param_info_dto):
    """Factory produces a valid ParamInfoDto with default values."""
    dto = make_param_info_dto()
    assert dto.name == "param_01"
    assert dto.linear is True
    assert dto.symbol == "k"
    assert dto.meaning == "rate constant"
    assert dto.min_value is None
    assert dto.max_value is None


def test_param_info_dto_is_param_dto():
    """ParamInfoDto is a subclass of ParamDto."""
    from application.dtos.param_dto import ParamDto

    assert issubclass(ParamInfoDto, ParamDto)


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_param_info_dto_equality(make_param_info_dto):
    """ParamInfoDto instances with identical fields are equal."""
    assert make_param_info_dto() == make_param_info_dto()


def test_param_info_dto_inequality(make_param_info_dto):
    """ParamInfoDto instances with different symbols are not equal."""
    assert make_param_info_dto(symbol="k") != make_param_info_dto(symbol="lambda")
