"""Service class for managing Model entities and their relationships.

This service provides CRUD operations for Model entities as well as
methods for retrieving all related entities associated with a model:
compartments, parameters (with metadata), article, situation, and data.

All persistence is delegated to Peewee-backed repositories in the
infrastructure layer; this service contains no ORM calls.
"""

from __future__ import annotations

from dtos import (
    ArticleDto,
    CompartmentDto,
    DataDto,
    FiltersDto,
    ModelDto,
    ModelInfoDto,
    ParamInfoDto,
    SituationDto,
)
from infrastructure.database.repositories import (
    SqliteArticleRepository,
    SqliteCompartmentRepository,
    SqliteDataRepository,
    SqliteModelCompartmentRepository,
    SqliteModelParamRepository,
    SqliteModelRepository,
    SqliteParamRepository,
    SqliteSituationRepository,
)

logger = __import__("logging").getLogger(__name__)


class ModelService:
    """Service class for managing Model entities and their relationships."""

    def __init__(self) -> None:
        self._model_repo = SqliteModelRepository()
        self._article_repo = SqliteArticleRepository()
        self._situation_repo = SqliteSituationRepository()
        self._data_repo = SqliteDataRepository()
        self._param_repo = SqliteParamRepository()
        self._compartment_repo = SqliteCompartmentRepository()
        self._model_compartment_repo = SqliteModelCompartmentRepository()
        self._model_param_repo = SqliteModelParamRepository()

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def create(self, name: str, situation: str, article: str, data: str | None):
        """Creates a new model.

        Args:
            name: Unique identifier of the model (primary key).
            situation: Name of the associated situation.
            article: Name of the associated article.
            data: Optional name of the associated data entry.

        Returns:
            The created domain Model entity.

        Raises:
            DuplicateError: If a model with the same name already exists.
        """
        from domain.models.model import Model as DomainModel

        model = DomainModel(
            name=name,
            situation=situation,
            article=article,
            data=data,
        )
        return self._model_repo.add(model)

    def get_by_id(self, name: str):
        """Retrieves a model by its unique identifier.

        Args:
            name: The unique identifier of the model to retrieve.

        Returns:
            The domain Model entity matching the given ID.

        Raises:
            NotFoundError: If no model is found with the given name.
        """
        return self._model_repo.get(name)

    def to_list(self, filters: FiltersDto | None = None):
        """Retrieves a list of models with optional filtering.

        Args:
            filters: Optional FiltersDto containing filter criteria.

        Returns:
            list[ModelDto]: A list of ModelDto objects representing
                the filtered models.
        """
        models = self._model_repo.find_filtered(filters)
        return [self._model_to_dto(m) for m in models]

    def update(self):
        """Placeholder for future update functionality."""
        return

    def delete(self, name: str) -> bool:
        """Deletes a model and removes all its relationships.

        Args:
            name: The unique identifier of the model to delete.

        Returns:
            bool: True if the model was successfully deleted.

        Raises:
            NotFoundError: If no model is found with the given name.
        """
        self._model_compartment_repo.remove(name)
        self._model_param_repo.remove(name)
        self._model_repo.remove(name)
        logger.info(f"Model deleted: {name}")
        return True

    # ------------------------------------------------------------------
    # Related-entity retrieval
    # ------------------------------------------------------------------

    def get_compartments(self, name: str) -> list[CompartmentDto]:
        """Retrieves all compartments associated with a model."""
        self.get_by_id(name)  # raise NotFoundError if model missing
        relationships = self._model_compartment_repo.get_by_model(name)
        return [
            CompartmentDto(name=rel.compartment, expression=rel.expression) for rel in relationships
        ]

    def get_params(self, name: str) -> list[ParamInfoDto]:
        """Retrieves all parameters associated with a model with metadata."""
        self.get_by_id(name)  # raise NotFoundError if model missing
        relationships = self._model_param_repo.get_by_model(name)
        return [
            ParamInfoDto(
                name=rel.param,
                linear=rel.linear,
                symbol=rel.symbol,
                meaning=rel.meaning,
                min_value=rel.min_value,
                max_value=rel.max_value,
            )
            for rel in relationships
        ]

    def get_article(self, name: str) -> ArticleDto:
        """Retrieves the article associated with a model."""
        model = self.get_by_id(name)
        article = self._article_repo.get(model.article)
        return ArticleDto(name=article.name, author=article.author, date=article.date)

    def get_situation(self, name: str) -> SituationDto:
        """Retrieves the situation associated with a model."""
        model = self.get_by_id(name)
        situation = self._situation_repo.get(model.situation)
        return SituationDto(name=situation.name, description=situation.description)

    def get_data(self, name: str) -> DataDto | None:
        """Retrieves the data entry associated with a model."""
        model = self.get_by_id(name)
        if model.data is None:
            return None
        data = self._data_repo.get(model.data)
        return DataDto(name=data.name, date=data.date, place=data.place, source=data.source)

    def get_all(self, name: str) -> ModelInfoDto:
        """Retrieves complete information about a model."""
        model_info = self._model_repo.get_full(name)
        return ModelInfoDto(
            name=model_info.name,
            compartments=[
                CompartmentDto(name=c.compartment, expression=c.expression)
                for c in model_info.compartments
            ],
            params=[
                ParamInfoDto(
                    name=p.param,
                    linear=p.linear,
                    symbol=p.symbol,
                    meaning=p.meaning,
                    min_value=p.min_value,
                    max_value=p.max_value,
                )
                for p in model_info.params
            ],
            situation=SituationDto(
                name=model_info.situation.name,
                description=model_info.situation.description,
            ),
            article=ArticleDto(
                name=model_info.article.name,
                author=model_info.article.author,
                date=model_info.article.date,
            ),
            data=(
                DataDto(
                    name=model_info.data.name,
                    date=model_info.data.date,
                    place=model_info.data.place,
                    source=model_info.data.source,
                )
                if model_info.data
                else None
            ),
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _model_to_dto(model) -> ModelDto:
        """Convert a domain Model entity to a ModelDto (basic info only)."""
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
