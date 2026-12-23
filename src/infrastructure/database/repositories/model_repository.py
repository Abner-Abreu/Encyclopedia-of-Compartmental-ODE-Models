"""SQLite repository for :class:`~domain.models.model.Model` entities.

Implements the domain :class:`~domain.repositories.model_repository.ModelRepository`
protocol, adding filtered listing (``find_filtered``) and full-aggregate
retrieval (``get_full``) on top of base CRUD.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from domain.models.article import Article as DomainArticle
from domain.models.data import Data as DomainData
from domain.models.model import Model as DomainModel
from domain.models.model_compartment import ModelCompartment as DomainModelCompartment
from domain.models.model_info import ModelInfo as DomainModelInfo
from domain.models.model_param import ModelParam as DomainModelParam
from domain.models.situation import Situation as DomainSituation
from domain.repositories.model_repository import ModelRepository
from infrastructure.database.tables import Article as PeeweeArticle
from infrastructure.database.tables import Compartment as PeeweeCompartment
from infrastructure.database.tables import Data as PeeweeData
from infrastructure.database.tables import Model as PeeweeModel
from infrastructure.database.tables import ModelCompartment as PeeweeModelCompartment
from infrastructure.database.tables import ModelParam as PeeweeModelParam
from infrastructure.database.tables import Param as PeeweeParam
from infrastructure.database.tables import Situation as PeeweeSituation

from .base import SqliteRepository

if TYPE_CHECKING:
    from collections.abc import Sequence

    from dtos import FiltersDto


class SqliteModelRepository(SqliteRepository[DomainModel], ModelRepository):
    """Peewee-backed repository for Model domain entities.

    Adds :meth:`find_filtered` and :meth:`get_full` beyond the base CRUD
    operations.  All Peewee query/filter logic previously lived in
    :class:`services.model_services.ModelService`; it now lives here.
    """

    def __init__(self) -> None:
        super().__init__(PeeweeModel)

    # ------------------------------------------------------------------
    # Conversion
    # ------------------------------------------------------------------

    def _to_peewee(self, entity: DomainModel) -> PeeweeModel:
        return PeeweeModel(
            name=entity.name,
            article=entity.article,
            situation=entity.situation,
            data=entity.data,
        )

    def _to_domain(self, peewee: PeeweeModel) -> DomainModel:
        return DomainModel(
            name=peewee.name,
            situation=peewee.situation,
            article=peewee.article,
            data=peewee.data,
        )

    # ------------------------------------------------------------------
    # Model-specific queries
    # ------------------------------------------------------------------

    def find_filtered(self, filters: FiltersDto | None) -> Sequence[DomainModel]:
        """Return models matching ``filters``, ordered by name ascending.

        Mirrors the query logic previously in ``ModelService.to_list``:
        partial matches on name/parameter/compartment/situation/article,
        plus an ``all_linear`` predicate.
        """
        from peewee import JOIN, fn

        query = PeeweeModel.select()

        if filters is None:
            return [self._to_domain(m) for m in query.order_by(PeeweeModel.name.asc())]

        if filters.name_contains:
            query = query.where(PeeweeModel.name.contains(filters.name_contains))

        if filters.parameter_contains:
            subquery = (
                PeeweeModelParam.select(PeeweeModelParam.model)
                .join(PeeweeParam, JOIN.LEFT_OUTER)
                .where(PeeweeParam.name.contains(filters.parameter_contains))
            )
            query = query.where(PeeweeModel.name.in_(subquery))

        if filters.compartment_contains:
            subquery = (
                PeeweeModelCompartment.select(PeeweeModelCompartment.model)
                .join(PeeweeCompartment, JOIN.LEFT_OUTER)
                .where(PeeweeCompartment.name.contains(filters.compartment_contains))
            )
            query = query.where(PeeweeModel.name.in_(subquery))

        if filters.situation_contains:
            query = query.where(PeeweeModel.situation.contains(filters.situation_contains))

        if filters.article_contains:
            query = query.where(PeeweeModel.article.contains(filters.article_contains))

        if filters.all_linear:
            query = query.where(
                ~fn.EXISTS(
                    PeeweeModelParam.select().where(
                        (PeeweeModelParam.model == PeeweeModel.name) & (~PeeweeModelParam.linear)
                    )
                )
            )

        query = query.order_by(PeeweeModel.name.asc())

        return [self._to_domain(m) for m in query]

    def get_full(self, name: str) -> DomainModelInfo:
        """Return the full aggregate (model + all related entities) by name.

        Mirrors ``ModelService.get_all``: assembles compartments, params,
        article, situation, and data into a single :class:`ModelInfo`.
        """
        from peewee import DoesNotExist

        from domain.errors import NotFoundError

        try:
            peewee = PeeweeModel.get_by_id(name)
        except DoesNotExist:
            raise NotFoundError(f"Model '{name}' not found", error_code="NOT_FOUND") from None

        compartments = self._get_compartments(name)
        params = self._get_params(name)
        article = PeeweeArticle.get_by_id(peewee.article)
        situation = PeeweeSituation.get_by_id(peewee.situation)
        data = None
        if peewee.data:
            data = PeeweeData.get_by_id(peewee.data)

        return DomainModelInfo(
            name=peewee.name,
            compartments=compartments,
            params=params,
            situation=DomainSituation(name=situation.name, description=situation.description),
            article=DomainArticle(name=article.name, author=article.author, date=article.date),
            data=DomainData(
                name=data.name,
                place=data.place,
                date=data.date,
                source=data.source,
            )
            if data
            else None,
        )

    # ------------------------------------------------------------------
    # Helpers for the full-aggregate assembly
    # ------------------------------------------------------------------

    def _get_compartments(self, model_name: str) -> list[DomainModelCompartment]:
        query = (
            PeeweeModelCompartment.select(PeeweeModelCompartment, PeeweeCompartment)
            .join(PeeweeCompartment)
            .where(PeeweeModelCompartment.model == model_name)
        )
        return [
            DomainModelCompartment(
                model=row.model,
                compartment=row.compartment.name,
                expression=row.expression,
            )
            for row in query
        ]

    def _get_params(self, model_name: str) -> list[DomainModelParam]:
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
