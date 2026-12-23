"""SQLite repository for :class:`~domain.models.data.Data` entities."""

from __future__ import annotations

from domain.models.data import Data as DomainData
from domain.repositories.data_repository import DataRepository
from infrastructure.database.tables import Data as PeeweeData

from .base import SqliteRepository


class SqliteDataRepository(SqliteRepository[DomainData], DataRepository):
    """Peewee-backed repository for Data domain entities."""

    def __init__(self) -> None:
        super().__init__(PeeweeData)

    # ------------------------------------------------------------------
    # Conversion
    # ------------------------------------------------------------------

    def _to_peewee(self, entity: DomainData) -> PeeweeData:
        return PeeweeData(
            name=entity.name,
            place=entity.place,
            date=entity.date,
            source=entity.source,
        )

    def _to_domain(self, peewee: PeeweeData) -> DomainData:
        return DomainData(
            name=peewee.name,
            place=peewee.place,
            date=peewee.date,
            source=peewee.source,
        )
