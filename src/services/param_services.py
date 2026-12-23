"""Service class for managing Param entities and their relationships.

All persistence is delegated to Peewee-backed repositories in the
infrastructure layer; this service contains no ORM calls.
"""

from __future__ import annotations

from dtos import ModelDto, ParamDto
from infrastructure.database.repositories import (
    SqliteModelParamRepository,
    SqliteModelRepository,
    SqliteParamRepository,
)

logger = __import__("logging").getLogger(__name__)


class ParamService:
    """Service class for managing Param entities."""

    def __init__(self) -> None:
        self._param_repo = SqliteParamRepository()
        self._model_param_repo = SqliteModelParamRepository()
        self._model_repo = SqliteModelRepository()

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def create(self, name: str):
        """Creates a new parameter.

        Args:
            name: Unique identifier of the parameter (primary key).

        Returns:
            The created domain Param entity.

        Raises:
            DuplicateError: If a parameter with the same name already exists.
        """
        from domain.models.param import Param as DomainParam

        param = DomainParam(name=name)
        return self._param_repo.add(param)

    def get_by_id(self, name: str):
        """Retrieves a parameter by its unique identifier."""
        return self._param_repo.get(name)

    def to_list(self) -> list[ParamDto]:
        """Retrieves a list of all parameters in the system."""
        params = self._param_repo.list_all()
        return [ParamDto(name=p.name) for p in params]

    def update(self):
        """Placeholder for future update functionality."""
        return

    def delete(self, name: str) -> bool:
        """Deletes a parameter and removes all its relationships."""
        self.get_by_id(name)  # raise NotFoundError if missing
        models = self._model_repo.find_filtered(None)
        for m in models:
            rels = self._model_param_repo.get_by_model(m.name)
            for rel in rels:
                if rel.param == name:
                    self._model_param_repo.remove_relationship(m.name, name)
        self._param_repo.remove(name)
        logger.info(f"Param deleted: {name}")
        return True

    def get_models(self, name: str) -> list[ModelDto]:
        """Retrieves all models associated with a specific parameter."""
        self.get_by_id(name)  # raise NotFoundError if missing
        models = self._model_repo.find_filtered(None)
        result = []
        for m in models:
            rels = self._model_param_repo.get_by_model(m.name)
            if any(rel.param == name for rel in rels):
                result.append(_model_to_dto(m))
        return result

    def set_relation_to_model(
        self,
        modelName: str,
        paramName: str,
        linear: bool,
        meaning: str,
        symbol: str,
        min_value: float | None = None,
        max_value: float | None = None,
    ):
        """Creates a relationship between a model and a parameter with metadata."""
        # Validate bounds
        if min_value is not None and max_value is not None and min_value > max_value:
            raise ValueError(f"min_value ({min_value}) cannot exceed max_value ({max_value})")
        return self._model_param_repo.add_relationship(
            model=modelName,
            param=paramName,
            linear=linear,
            meaning=meaning,
            symbol=symbol,
            min_value=min_value,
            max_value=max_value,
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
