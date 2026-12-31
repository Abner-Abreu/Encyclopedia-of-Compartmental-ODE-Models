"""Unit tests for src.application.dtos.model_dto — ModelDto.

Covers construction with situation/article/data, optional data default,
inheritance from BaseDto, and equality.
"""

from datetime import date

import pytest

from application.dtos.article_dto import ArticleDto
from application.dtos.data_dto import DataDto
from application.dtos.model_dto import ModelDto
from application.dtos.situation_dto import SituationDto

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_model_dto():
    """Factory for ModelDto with sensible defaults."""

    def _make_model_dto(
        name="model_01",
        situation=None,
        article=None,
        data=None,
    ):
        if situation is None:
            situation = SituationDto(name="sit_01", description="desc")
        if article is None:
            article = ArticleDto(name="art_01", author="Author", date=date(2024, 1, 1))
        return ModelDto(name=name, situation=situation, article=article, data=data)

    return _make_model_dto


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "data_is_none"),
    [
        pytest.param("model_01", True, id="without_data"),
        pytest.param("model_02", False, id="with_data"),
    ],
)
def test_model_dto_construction(name, data_is_none):
    """ModelDto stores name, situation, article, and optional data as provided."""
    situation = SituationDto(name="sit_01", description="desc")
    article = ArticleDto(name="art_01", author="Author", date=date(2024, 1, 1))
    data = DataDto(name="dat_01", date=date(2024, 1, 1), place="Lab") if not data_is_none else None
    dto = ModelDto(name=name, situation=situation, article=article, data=data)
    assert dto.name == name
    assert dto.situation is situation
    assert dto.article is article
    assert dto.data == data


def test_model_dto_uses_factory_defaults(make_model_dto):
    """Factory produces a valid ModelDto with default values."""
    dto = make_model_dto()
    assert dto.name == "model_01"
    assert dto.situation.name == "sit_01"
    assert dto.article.name == "art_01"
    assert dto.data is None


def test_model_dto_data_defaults_to_none():
    """ModelDto.data defaults to None when not provided."""
    dto = ModelDto(
        name="m",
        situation=SituationDto(name="s", description="d"),
        article=ArticleDto(name="a", author="A", date=date(2024, 1, 1)),
    )
    assert dto.data is None


def test_model_dto_is_base_dto():
    """ModelDto is a subclass of BaseDto."""
    from application.dtos.base_dto import BaseDto

    assert issubclass(ModelDto, BaseDto)


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_model_dto_equality(make_model_dto):
    """ModelDto instances with identical fields are equal."""
    assert make_model_dto() == make_model_dto()


def test_model_dto_inequality(make_model_dto):
    """ModelDto instances with different names are not equal."""
    assert make_model_dto(name="a") != make_model_dto(name="b")
