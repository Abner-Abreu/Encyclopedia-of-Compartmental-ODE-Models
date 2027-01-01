"""Unit tests for src.domain.models.data — Data domain entity.

Covers construction, optional source default, immutability, and equality.
"""

from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from domain.models.data import Data

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_data():
    """Factory for Data entities with sensible defaults."""

    def _make_data(
        name="dat_alpha_01",
        place="Lab A",
        data_date=date(2024, 1, 1),
        source="http://example.com/source",
    ):
        return Data(name=name, place=place, date=data_date, source=source)

    return _make_data


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "place", "data_date", "source"),
    [
        pytest.param(
            "dat_01",
            "Lab B",
            date(2023, 6, 15),
            "http://example.com/source_b",
            id="full_with_source",
        ),
        pytest.param(
            "dat_02",
            "Field C",
            date(2024, 3, 1),
            None,
            id="source_is_none",
        ),
    ],
)
def test_data_construction(name, place, data_date, source):
    """Data stores name, place, date, and optional source as provided."""
    data = Data(name=name, place=place, date=data_date, source=source)
    assert data.name == name
    assert data.place == place
    assert data.date == data_date
    assert data.source == source


def test_data_uses_factory_defaults(make_data):
    """Factory produces a valid Data with default values."""
    data = make_data()
    assert data.name == "dat_alpha_01"
    assert data.place == "Lab A"
    assert data.date == date(2024, 1, 1)
    assert data.source == "http://example.com/source"


def test_data_source_defaults_to_none():
    """Data.source defaults to None when not provided."""
    data = Data(name="dat_01", place="Lab", date=date(2024, 1, 1))
    assert data.source is None


# ---------------------------------------------------------------------------
# Immutability (frozen dataclass)
# ---------------------------------------------------------------------------


def test_data_is_frozen(make_data):
    """Data fields cannot be reassigned after construction."""
    data = make_data()
    with pytest.raises(FrozenInstanceError, match="cannot assign to field"):
        data.name = "new_name"


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_data_equality(make_data):
    """Data entries with identical fields are equal."""
    assert make_data() == make_data()


def test_data_inequality(make_data):
    """Data entries with different names are not equal."""
    assert make_data(name="dat_01") != make_data(name="dat_02")
