"""Unit tests for src.application.dtos.data_dto — DataDto.

Covers construction with optional source, inheritance from BaseDto,
and equality.
"""

from datetime import date

import pytest

from application.dtos.data_dto import DataDto

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_data_dto():
    """Factory for DataDto with sensible defaults."""

    def _make_data_dto(
        name="dat_01",
        data_date=date(2024, 1, 1),
        place="Lab A",
        source="http://example.com",
    ):
        return DataDto(name=name, date=data_date, place=place, source=source)

    return _make_data_dto


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "data_date", "place", "source"),
    [
        pytest.param(
            "dat_01",
            date(2024, 1, 1),
            "Lab B",
            "http://example.com/b",
            id="with_source",
        ),
        pytest.param(
            "dat_02",
            date(2023, 6, 15),
            "Field C",
            None,
            id="source_is_none",
        ),
    ],
)
def test_data_dto_construction(name, data_date, place, source):
    """DataDto stores name, date, place, and optional source as provided."""
    dto = DataDto(name=name, date=data_date, place=place, source=source)
    assert dto.name == name
    assert dto.date == data_date
    assert dto.place == place
    assert dto.source == source


def test_data_dto_uses_factory_defaults(make_data_dto):
    """Factory produces a valid DataDto with default values."""
    dto = make_data_dto()
    assert dto.name == "dat_01"
    assert dto.date == date(2024, 1, 1)
    assert dto.place == "Lab A"
    assert dto.source == "http://example.com"


def test_data_dto_source_defaults_to_none():
    """DataDto.source defaults to None when not provided."""
    dto = DataDto(name="dat_01", date=date(2024, 1, 1), place="Lab")
    assert dto.source is None


def test_data_dto_is_base_dto():
    """DataDto is a subclass of BaseDto."""
    from application.dtos.base_dto import BaseDto

    assert issubclass(DataDto, BaseDto)


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_data_dto_equality(make_data_dto):
    """DataDto instances with identical fields are equal."""
    assert make_data_dto() == make_data_dto()


def test_data_dto_inequality(make_data_dto):
    """DataDto instances with different names are not equal."""
    assert make_data_dto(name="a") != make_data_dto(name="b")
