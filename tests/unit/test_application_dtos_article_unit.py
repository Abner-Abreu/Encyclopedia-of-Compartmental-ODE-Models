"""Unit tests for src.application.dtos.article_dto — ArticleDto.

Covers construction with author and date, inheritance from BaseDto,
and equality.
"""

from datetime import date

import pytest

from application.dtos.article_dto import ArticleDto

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_article_dto():
    """Factory for ArticleDto with sensible defaults."""

    def _make_article_dto(name="art_01", author="Author", article_date=date(2024, 1, 1)):
        return ArticleDto(name=name, author=author, date=article_date)

    return _make_article_dto


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "author", "article_date"),
    [
        pytest.param("art_01", "Author One", date(2024, 1, 1), id="minimal"),
        pytest.param(
            "article_alpha_01",
            "Jane Doe",
            date(2023, 6, 15),
            id="long_author",
        ),
    ],
)
def test_article_dto_construction(name, author, article_date):
    """ArticleDto stores name, author, and date as provided."""
    dto = ArticleDto(name=name, author=author, date=article_date)
    assert dto.name == name
    assert dto.author == author
    assert dto.date == article_date


def test_article_dto_uses_factory_defaults(make_article_dto):
    """Factory produces a valid ArticleDto with default values."""
    dto = make_article_dto()
    assert dto.name == "art_01"
    assert dto.author == "Author"
    assert dto.date == date(2024, 1, 1)


def test_article_dto_is_base_dto():
    """ArticleDto is a subclass of BaseDto."""
    from application.dtos.base_dto import BaseDto

    assert issubclass(ArticleDto, BaseDto)


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_article_dto_equality(make_article_dto):
    """ArticleDto instances with identical fields are equal."""
    assert make_article_dto() == make_article_dto()


def test_article_dto_inequality(make_article_dto):
    """ArticleDto instances with different authors are not equal."""
    assert make_article_dto(author="A") != make_article_dto(author="B")
