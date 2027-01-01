"""Unit tests for src.application.dtos.situation_dto — SituationDto.

Covers construction with optional description, inheritance from BaseDto,
and equality.
"""

import pytest

from application.dtos.situation_dto import SituationDto

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_situation_dto():
    """Factory for SituationDto with sensible defaults."""

    def _make_situation_dto(name="sit_01", description="A situation"):
        return SituationDto(name=name, description=description)

    return _make_situation_dto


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
def test_situation_dto_construction(name, description):
    """SituationDto stores name and optional description as provided."""
    dto = SituationDto(name=name, description=description)
    assert dto.name == name
    assert dto.description == description


def test_situation_dto_uses_factory_defaults(make_situation_dto):
    """Factory produces a valid SituationDto with default values."""
    dto = make_situation_dto()
    assert dto.name == "sit_01"
    assert dto.description == "A situation"


def test_situation_dto_description_defaults_to_none():
    """SituationDto.description defaults to None when not provided."""
    dto = SituationDto(name="sit_01")
    assert dto.description is None


def test_situation_dto_is_base_dto():
    """SituationDto is a subclass of BaseDto."""
    from application.dtos.base_dto import BaseDto

    assert issubclass(SituationDto, BaseDto)


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_situation_dto_equality(make_situation_dto):
    """SituationDto instances with identical fields are equal."""
    assert make_situation_dto() == make_situation_dto()


def test_situation_dto_inequality(make_situation_dto):
    """SituationDto instances with different names are not equal."""
    assert make_situation_dto(name="a") != make_situation_dto(name="b")
