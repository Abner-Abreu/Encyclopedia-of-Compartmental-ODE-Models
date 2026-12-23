"""SQLite repository for :class:`~domain.models.article.Article` entities."""

from __future__ import annotations

from domain.models.article import Article as DomainArticle
from domain.repositories.article_repository import ArticleRepository
from infrastructure.database.tables import Article as PeeweeArticle

from .base import SqliteRepository


class SqliteArticleRepository(SqliteRepository[DomainArticle], ArticleRepository):
    """Peewee-backed repository for Article domain entities."""

    def __init__(self) -> None:
        super().__init__(PeeweeArticle)

    # ------------------------------------------------------------------
    # Conversion
    # ------------------------------------------------------------------

    def _to_peewee(self, entity: DomainArticle) -> PeeweeArticle:
        return PeeweeArticle(
            name=entity.name,
            author=entity.author,
            date=entity.date,
        )

    def _to_domain(self, peewee: PeeweeArticle) -> DomainArticle:
        return DomainArticle(
            name=peewee.name,
            author=peewee.author,
            date=peewee.date,
        )
