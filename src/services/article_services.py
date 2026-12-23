"""Service class for managing Article entities and their relationships.

All persistence is delegated to Peewee-backed repositories in the
infrastructure layer; this service contains no ORM calls.
"""

from __future__ import annotations

from dtos import ArticleDto, ModelDto
from infrastructure.database.repositories import (
    SqliteArticleRepository,
    SqliteModelRepository,
)

logger = __import__("logging").getLogger(__name__)


class ArticleService:
    """Service class for managing Article entities."""

    def __init__(self) -> None:
        self._article_repo = SqliteArticleRepository()
        self._model_repo = SqliteModelRepository()

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def create(self, name: str, author: str, date):
        """Creates a new article.

        Args:
            name: Unique identifier of the article (primary key).
            author: Full name of the article's author.
            date: Publication date of the article.

        Returns:
            The created domain Article entity.

        Raises:
            DuplicateError: If an article with the same name already exists.
        """
        from domain.models.article import Article as DomainArticle

        article = DomainArticle(name=name, author=author, date=date)
        return self._article_repo.add(article)

    def get_by_id(self, name: str):
        """Retrieves an article by its unique identifier."""
        return self._article_repo.get(name)

    def to_list(self) -> list[ArticleDto]:
        """Retrieves a list of all articles in the system."""
        articles = self._article_repo.list_all()
        return [ArticleDto(name=a.name, author=a.author, date=a.date) for a in articles]

    def update(self):
        """Placeholder for future update functionality."""
        return

    def delete(self, name: str) -> bool:
        """Deletes an article and removes all its relationships."""
        self.get_by_id(name)  # raise NotFoundError if missing
        # Cascade-delete models that reference this article
        models = self._model_repo.find_filtered(None)
        for m in models:
            if m.article == name:
                self._model_repo.remove(m.name)
        self._article_repo.remove(name)
        logger.info(f"Article deleted: {name}")
        return True

    # ------------------------------------------------------------------
    # Related-entity retrieval
    # ------------------------------------------------------------------

    def get_models(self, name: str) -> list[ModelDto]:
        """Retrieves all models associated with a specific article."""
        self.get_by_id(name)  # raise NotFoundError if missing
        models = self._model_repo.find_filtered(None)
        return [_model_to_dto(m) for m in models if m.article == name]


def _model_to_dto(model) -> ModelDto:
    """Convert a domain Model entity to a ModelDto (basic info only)."""
    from dtos import ArticleDto, DataDto, SituationDto
    from infrastructure.database.repositories import (
        SqliteArticleRepository,
        SqliteDataRepository,
        SqliteSituationRepository,
    )

    article = SqliteArticleRepository().get(model.article)
    situation = SqliteSituationRepository().get(model.situation)
    data = None
    if model.data:
        data = SqliteDataRepository().get(model.data)

    return ModelDto(
        name=model.name,
        situation=SituationDto(name=situation.name, description=situation.description),
        article=ArticleDto(name=article.name, author=article.author, date=article.date),
        data=(
            DataDto(
                name=data.name,
                date=data.date,
                place=data.place,
                source=data.source,
            )
            if data
            else None
        ),
    )
