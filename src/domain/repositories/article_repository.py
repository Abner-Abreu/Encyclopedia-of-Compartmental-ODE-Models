"""Article repository protocol."""

from typing import Protocol

from domain.models.article import Article
from domain.repositories.base import Repository


class ArticleRepository(Repository[Article], Protocol):
    """Repository for :class:`~domain.models.article.Article` entities."""
