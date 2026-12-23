"""Service class for managing Compartment entities and their relationships.

All persistence is delegated to Peewee-backed repositories in the
infrastructure layer; this service contains no ORM calls.
"""

from __future__ import annotations

from dtos import CompartmentDto, ModelDto
from infrastructure.database.repositories import (
    SqliteCompartmentRepository,
    SqliteModelCompartmentRepository,
    SqliteModelRepository,
)

logger = __import__("logging").getLogger(__name__)


class CompartmentService:
    """Service class for managing Compartment entities."""

    def __init__(self) -> None:
        self._compartment_repo = SqliteCompartmentRepository()
        self._model_compartment_repo = SqliteModelCompartmentRepository()
        self._model_repo = SqliteModelRepository()

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def create(self, name: str):
        """Creates a new compartment.

        Args:
            name: Unique identifier of the compartment (primary key).

        Returns:
            The created domain Compartment entity.

        Raises:
            DuplicateError: If a compartment with the same name already exists.
        """
        from domain.models.compartment import Compartment as DomainCompartment

        compartment = DomainCompartment(name=name)
        return self._compartment_repo.add(compartment)

    def get_by_id(self, name: str):
        """Retrieves a compartment by its unique identifier."""
        return self._compartment_repo.get(name)

    def to_list(self) -> list[CompartmentDto]:
        """Retrieves a list of all compartments in the system."""
        compartments = self._compartment_repo.list_all()
        return [CompartmentDto(name=c.name, expression="") for c in compartments]

    def update(self):
        """Placeholder for future update functionality."""
        return

    def delete(self, name: str) -> bool:
        """Deletes a compartment and removes all its relationships."""
        self.get_by_id(name)  # raise NotFoundError if missing
        models = self._model_repo.find_filtered(None)
        for m in models:
            rels = self._model_compartment_repo.get_by_model(m.name)
            for rel in rels:
                if rel.compartment == name:
                    self._model_compartment_repo.remove_relationship(m.name, name)
        self._compartment_repo.remove(name)
        logger.info(f"Compartment deleted: {name}")
        return True

    def get_models(self, name: str) -> list[ModelDto]:
        """Retrieves all models associated with a specific compartment."""
        self.get_by_id(name)  # raise NotFoundError if missing
        models = self._model_repo.find_filtered(None)
        result = []
        for m in models:
            rels = self._model_compartment_repo.get_by_model(m.name)
            if any(rel.compartment == name for rel in rels):
                result.append(_model_to_dto(m))
        return result

    def set_relation_to_model(self, modelName: str, compartmentName: str, expression: str):
        """Creates a relationship between a model and a compartment."""
        return self._model_compartment_repo.add_relationship(
            model=modelName,
            compartment=compartmentName,
            expression=expression,
        )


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
