"""Service class for managing Data entities and their relationships.

All persistence is delegated to Peewee-backed repositories in the
infrastructure layer; this service contains no ORM calls.
"""

from __future__ import annotations

from dtos import DataDto, ModelDto
from infrastructure.database.repositories import (
    SqliteDataRepository,
    SqliteModelRepository,
)

logger = __import__("logging").getLogger(__name__)


class DataService:
    """Service class for managing Data entities."""

    def __init__(self) -> None:
        self._data_repo = SqliteDataRepository()
        self._model_repo = SqliteModelRepository()

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def create(self, name: str, place: str, date, source: str):
        """Creates a new data entry.

        Args:
            name: Unique identifier of the data entry (primary key).
            place: Location where the data was collected.
            date: Date when the data was collected.
            source: Source of the data set.

        Returns:
            The created domain Data entity.

        Raises:
            DuplicateError: If a data entry with the same name already exists.
        """
        from domain.models.data import Data as DomainData

        data = DomainData(name=name, place=place, date=date, source=source)
        return self._data_repo.add(data)

    def get_by_id(self, name: str):
        """Retrieves a data entry by its unique identifier."""
        return self._data_repo.get(name)

    def to_list(self) -> list[DataDto]:
        """Retrieves a list of all data entries in the system."""
        data_entries = self._data_repo.list_all()
        return [
            DataDto(name=d.name, date=d.date, place=d.place, source=d.source) for d in data_entries
        ]

    def update(self):
        """Placeholder for future update functionality."""
        return

    def delete(self, name: str) -> bool:
        """Deletes a data entry and removes all its relationships."""
        self.get_by_id(name)  # raise NotFoundError if missing
        models = self._model_repo.find_filtered(None)
        for m in models:
            if m.data == name:
                self._model_repo.remove(m.name)
        self._data_repo.remove(name)
        logger.info(f"Data deleted: {name}")
        return True

    def get_models(self, name: str) -> list[ModelDto]:
        """Retrieves all models associated with a specific data entry."""
        self.get_by_id(name)  # raise NotFoundError if missing
        models = self._model_repo.find_filtered(None)
        return [_model_to_dto(m) for m in models if m.data == name]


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
