"""SQLite repository for :class:`~domain.models.model_param.ModelParam` entities.

This is a junction table (composite primary key: model + param), so the
base single-ID CRUD methods are overridden to work with a model name
and param name pair.
"""

from __future__ import annotations

from domain.models.model_param import ModelParam as DomainModelParam
from domain.repositories.model_param_repository import ModelParamRepository
from infrastructure.database.tables import ModelParam as PeeweeModelParam
from infrastructure.database.tables import Param as PeeweeParam

from .base import SqliteRepository


class SqliteModelParamRepository(SqliteRepository[DomainModelParam], ModelParamRepository):
    """Peewee-backed repository for ModelParam junction entities."""

    def __init__(self) -> None:
        super().__init__(PeeweeModelParam)

    # ------------------------------------------------------------------
    # Conversion
    # ------------------------------------------------------------------

    def _to_peewee(self, entity: DomainModelParam) -> PeeweeModelParam:
        return PeeweeModelParam(
            model=entity.model,
            param=entity.param,
            linear=entity.linear,
            meaning=entity.meaning,
            symbol=entity.symbol,
            min_value=entity.min_value,
            max_value=entity.max_value,
        )

    def _to_domain(self, peewee: PeeweeModelParam) -> DomainModelParam:
        return DomainModelParam(
            model=peewee.model,
            param=peewee.param,
            linear=peewee.linear,
            meaning=peewee.meaning,
            symbol=peewee.symbol,
            min_value=peewee.min_value,
            max_value=peewee.max_value,
        )

    # ------------------------------------------------------------------
    # Composite-key overrides (base uses single-string id)
    # ------------------------------------------------------------------

    def get(self, id: str) -> DomainModelParam:
        """Retrieve a relationship by model name (first match)."""
        from peewee import DoesNotExist

        try:
            peewee = PeeweeModelParam.select().where(PeeweeModelParam.model == id).get()
        except DoesNotExist:
            from domain.errors import NotFoundError

            raise NotFoundError(
                f"ModelParam for model '{id}' not found",
                error_code="NOT_FOUND",
            ) from None
        return self._to_domain(peewee)

    def remove(self, id: str) -> None:
        """Remove all relationships for the given model name."""
        (PeeweeModelParam.delete().where(PeeweeModelParam.model == id).execute())

    def exists(self, id: str) -> bool:
        return (
            PeeweeModelParam.select()
            .where(
                PeeweeModelParam.model == id  # type: ignore[attr-defined]
            )
            .exists()
        )

    # ------------------------------------------------------------------
    # Junction-specific operations
    # ------------------------------------------------------------------

    def get_by_model(self, model_name: str) -> list[DomainModelParam]:
        """Return all parameter relationships for a model, joined with
        param names."""
        query = (
            PeeweeModelParam.select(PeeweeModelParam, PeeweeParam)
            .join(PeeweeParam)
            .where(PeeweeModelParam.model == model_name)
        )
        return [
            DomainModelParam(
                model=row.model,
                param=row.param.name,
                linear=row.linear,
                meaning=row.meaning,
                symbol=row.symbol,
                min_value=row.min_value,
                max_value=row.max_value,
            )
            for row in query
        ]

    def add_relationship(
        self,
        model: str,
        param: str,
        linear: bool,
        meaning: str,
        symbol: str,
        min_value: float | None = None,
        max_value: float | None = None,
    ) -> DomainModelParam:
        """Create a model <-> param relationship."""
        from peewee import IntegrityError

        try:
            peewee = PeeweeModelParam.create(
                model=model,
                param=param,
                linear=linear,
                meaning=meaning,
                symbol=symbol,
                min_value=min_value,
                max_value=max_value,
            )
        except IntegrityError as exc:
            from domain.errors import DuplicateError

            raise DuplicateError(
                f"ModelParam {model}/{param} already exists",
                error_code="DUPLICATE",
            ) from exc
        return self._to_domain(peewee)

    def remove_relationship(self, model: str, param: str) -> None:
        """Remove a single model <-> param relationship."""
        from peewee import DoesNotExist

        try:
            (
                PeeweeModelParam.delete()
                .where((PeeweeModelParam.model == model) & (PeeweeModelParam.param == param))
                .execute()
            )
        except DoesNotExist:
            from domain.errors import NotFoundError

            raise NotFoundError(
                f"ModelParam {model}/{param} not found",
                error_code="NOT_FOUND",
            ) from None
