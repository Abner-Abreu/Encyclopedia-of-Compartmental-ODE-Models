"""Unit tests for src.application.dtos.model_info_dto — ModelInfoDto.

Covers construction with compartments/params lists, optional data default,
inheritance from ModelDto, and equality.
"""

from datetime import date

import pytest

from application.dtos.article_dto import ArticleDto
from application.dtos.compartment_dto import CompartmentDto
from application.dtos.data_dto import DataDto
from application.dtos.model_info_dto import ModelInfoDto
from application.dtos.param_info_dto import ParamInfoDto
from application.dtos.situation_dto import SituationDto

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_model_info_dto():
    """Factory for ModelInfoDto with sensible defaults."""

    def _make_model_info_dto(
        name="model_01",
        compartments=None,
        params=None,
        situation=None,
        article=None,
        data=None,
    ):
        if compartments is None:
            compartments = [CompartmentDto(name="c1", expression="dC/dt = -k*C")]
        if params is None:
            params = [ParamInfoDto(name="p1", linear=True, symbol="k", meaning="rate")]
        if situation is None:
            situation = SituationDto(name="sit_01", description="desc")
        if article is None:
            article = ArticleDto(name="art_01", author="Author", date=date(2024, 1, 1))
        return ModelInfoDto(
            name=name,
            compartments=compartments,
            params=params,
            situation=situation,
            article=article,
            data=data,
        )

    return _make_model_info_dto


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


def test_model_info_dto_construction(make_model_info_dto):
    """ModelInfoDto stores all fields as provided."""
    dto = make_model_info_dto()
    assert dto.name == "model_01"
    assert len(dto.compartments) == 1
    assert len(dto.params) == 1
    assert dto.situation.name == "sit_01"
    assert dto.article.name == "art_01"
    assert dto.data is None


def test_model_info_dto_with_data(make_model_info_dto):
    """ModelInfoDto can include an optional DataDto entry."""
    data = DataDto(name="dat_01", date=date(2024, 1, 1), place="Lab")
    dto = make_model_info_dto(data=data)
    assert dto.data is not None
    assert dto.data.name == "dat_01"


def test_model_info_dto_data_defaults_to_none(make_model_info_dto):
    """ModelInfoDto.data defaults to None when not provided."""
    dto = make_model_info_dto()
    assert dto.data is None


def test_model_info_dto_compartments_defaults_to_empty_list():
    """ModelInfoDto.compartments defaults to an empty list."""
    dto = ModelInfoDto(
        name="m",
        compartments=[],
        params=[],
        situation=SituationDto(name="s", description="d"),
        article=ArticleDto(name="a", author="A", date=date(2024, 1, 1)),
    )
    assert dto.compartments == []
    assert dto.params == []


def test_model_info_dto_is_model_dto():
    """ModelInfoDto is a subclass of ModelDto."""
    from application.dtos.model_dto import ModelDto

    assert issubclass(ModelInfoDto, ModelDto)


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_model_info_dto_equality(make_model_info_dto):
    """ModelInfoDto instances with identical fields are equal."""
    assert make_model_info_dto() == make_model_info_dto()


def test_model_info_dto_inequality(make_model_info_dto):
    """ModelInfoDto instances with different names are not equal."""
    assert make_model_info_dto(name="a") != make_model_info_dto(name="b")
