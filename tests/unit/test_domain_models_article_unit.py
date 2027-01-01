"""Unit tests for src.domain.models.article — Article domain entity.

Covers construction, immutability (frozen dataclass), and equality.
"""

from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from domain.models.article import Article

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_article():
    """Factory for Article entities with sensible defaults."""

    def _make_article(
        name="art_alpha_01",
        author="Test Author",
        pub_date=date(2024, 1, 1),
    ):
        return Article(name=name, author=author, date=pub_date)

    return _make_article


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "author", "pub_date", "expected_name", "expected_author", "expected_date"),
    [
        pytest.param(
            "art_01",
            "Author One",
            date(2024, 1, 1),
            "art_01",
            "Author One",
            date(2024, 1, 1),
            id="minimal_valid",
        ),
        pytest.param(
            "article_alpha_01",
            "Jane Doe",
            date(2023, 6, 15),
            "article_alpha_01",
            "Jane Doe",
            date(2023, 6, 15),
            id="long_name",
        ),
    ],
)
def test_article_construction(
    name, author, pub_date, expected_name, expected_author, expected_date
):
    """Article stores name, author, and date as provided."""
    article = Article(name=name, author=author, date=pub_date)
    assert article.name == expected_name
    assert article.author == expected_author
    assert article.date == expected_date


def test_article_uses_factory_defaults(make_article):
    """Factory produces a valid Article with default values."""
    article = make_article()
    assert article.name == "art_alpha_01"
    assert article.author == "Test Author"
    assert article.date == date(2024, 1, 1)


# ---------------------------------------------------------------------------
# Immutability (frozen dataclass)
# ---------------------------------------------------------------------------


def test_article_is_frozen(make_article):
    """Article fields cannot be reassigned after construction."""
    article = make_article()
    with pytest.raises(FrozenInstanceError, match="cannot assign to field"):
        article.name = "new_name"


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_article_equality(make_article):
    """Articles with identical fields are equal."""
    assert make_article() == make_article()


def test_article_inequality(make_article):
    """Articles with different names are not equal."""
    assert make_article(name="art_01") != make_article(name="art_02")
