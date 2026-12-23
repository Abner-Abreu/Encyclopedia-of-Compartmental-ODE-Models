"""SQLite repository for :class:`~domain.models.param.Param` entities."""

from __future__ import annotations

from domain.models.param import Param as DomainParam
from domain.repositories.param_repository import ParamRepository
from infrastructure.database.tables import Param as PeeweeParam

from .base import SqliteRepository


class SqliteParamRepository(SqliteRepository[DomainParam], ParamRepository):
    """Peewee-backed repository for Param domain entities."""

    def __init__(self) -> None:
        super().__init__(PeeweeParam)

    # ------------------------------------------------------------------
    # Conversion
    # ------------------------------------------------------------------

    def _to_peewee(self, entity: DomainParam) -> PeeweeParam:
        return PeeweeParam(name=entity.name)

    def _to_domain(self, peewee: PeeweeParam) -> DomainParam:
        return DomainParam(name=peewee.name)
