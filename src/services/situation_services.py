"""Service class for managing Situation entities and their relationships.

All persistence is delegated to Peewee-backed repositories in the
infrastructure layer; this service contains no ORM calls.
"""

from __future__ import annotations

from dtos import ModelDto, SituationDto
from infrastructure.database.repositories import (
    SqliteModelRepository,
    SqliteSituationRepository,
)

logger = __import__("logging").getLogger(__name__)


class SituationService:
    """Service class for managing Situation entities."""

    def __init__(self) -> None:
        self._situation_repo = SqliteSituationRepository()
        self._model_repo = SqliteModelRepository()

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def create(self, name: str, description: str):
        """Creates a new situation.

        Args:
            name: Unique identifier of the situation (primary key).
            description: Detailed description of the situation.

        Returns:
            The created domain Situation entity.

        Raises:
            DuplicateError: If a situation with the same name already exists.
        """
        from domain.models.situation import Situation as DomainSituation

        situation = DomainSituation(name=name, description=description)
        return self._situation_repo.add(situation)

    def get_by_id(self, name: str):
        """Retrieves a situation by its unique identifier."""
        return self._situation_repo.get(name)

    def to_list(self) -> list[SituationDto]:
        """Retrieves a list of all situations in the system."""
        situations = self._situation_repo.list_all()
        return [SituationDto(name=s.name, description=s.description) for s in situations]

    def update(self):
        """Placeholder for future update functionality."""
        return

    def delete(self, name: str) -> bool:
        """Deletes a situation and removes all its relationships."""
        self.get_by_id(name)  # raise NotFoundError if missing
        models = self._model_repo.find_filtered(None)
        for m in models:
            if m.situation == name:
                self._model_repo.remove(m.name)
        self._situation_repo.remove(name)
        logger.info(f"Situation deleted: {name}")
        return True

    def get_models(self, name: str) -> list[ModelDto]:
        """Retrieves all models associated with a specific situation."""
        self.get_by_id(name)  # raise NotFoundError if missing
        models = self._model_repo.find_filtered(None)
        return [_model_to_dto(m) for m in models if m.situation == name]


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
