"""Unit tests for src.domain.models.model_info — ModelInfo domain aggregate.

Covers construction, optional data default, immutability, and equality.
"""

from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from domain.models.article import Article
from domain.models.data import Data
from domain.models.model_compartment import ModelCompartment
from domain.models.model_info import ModelInfo
from domain.models.model_param import ModelParam
from domain.models.situation import Situation

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_model_info():
    """Factory for ModelInfo aggregates with sensible defaults."""

    def _make_model_info(
        name="model_alpha_01",
        compartments=None,
        params=None,
        situation=None,
        article=None,
        data=None,
    ):
        if compartments is None:
            compartments = [ModelCompartment(model="m", compartment="c", expression="dC/dt")]
        if params is None:
            params = [ModelParam(model="m", param="p", linear=True, meaning="rate", symbol="k")]
        if situation is None:
            situation = Situation(name="sit_01", description="A situation")
        if article is None:
            article = Article(name="art_01", author="Author", date=date(2024, 1, 1))
        return ModelInfo(
            name=name,
            compartments=compartments,
            params=params,
            situation=situation,
            article=article,
            data=data,
        )

    return _make_model_info


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


def test_model_info_construction(make_model_info):
    """ModelInfo stores all fields as provided."""
    info = make_model_info()
    assert info.name == "model_alpha_01"
    assert len(info.compartments) == 1
    assert len(info.params) == 1
    assert info.situation.name == "sit_01"
    assert info.article.name == "art_01"
    assert info.data is None


def test_model_info_with_data(make_model_info):
    """ModelInfo can include an optional Data entry."""
    data = Data(name="dat_01", place="Lab", date=date(2024, 1, 1))
    info = make_model_info(data=data)
    assert info.data is not None
    assert info.data.name == "dat_01"


def test_model_info_data_defaults_to_none(make_model_info):
    """ModelInfo.data defaults to None when not provided."""
    info = make_model_info()
    assert info.data is None


# ---------------------------------------------------------------------------
# Immutability (frozen dataclass)
# ---------------------------------------------------------------------------


def test_model_info_is_frozen(make_model_info):
    """ModelInfo fields cannot be reassigned after construction."""
    info = make_model_info()
    with pytest.raises(FrozenInstanceError, match="cannot assign to field"):
        info.name = "new_name"


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_model_info_equality(make_model_info):
    """ModelInfos with identical fields are equal."""
    assert make_model_info() == make_model_info()


def test_model_info_inequality(make_model_info):
    """ModelInfos with different names are not equal."""
    assert make_model_info(name="m_01") != make_model_info(name="m_02")
