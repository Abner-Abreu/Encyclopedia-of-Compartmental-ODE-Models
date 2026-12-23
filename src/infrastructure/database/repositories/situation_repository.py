"""SQLite repository for :class:`~domain.models.situation.Situation` entities."""

from __future__ import annotations

from domain.models.situation import Situation as DomainSituation
from domain.repositories.situation_repository import SituationRepository
from infrastructure.database.tables import Situation as PeeweeSituation

from .base import SqliteRepository


class SqliteSituationRepository(SqliteRepository[DomainSituation], SituationRepository):
    """Peewee-backed repository for Situation domain entities."""

    def __init__(self) -> None:
        super().__init__(PeeweeSituation)

    # ------------------------------------------------------------------
    # Conversion
    # ------------------------------------------------------------------

    def _to_peewee(self, entity: DomainSituation) -> PeeweeSituation:
        return PeeweeSituation(
            name=entity.name,
            description=entity.description,
        )

    def _to_domain(self, peewee: PeeweeSituation) -> DomainSituation:
        return DomainSituation(
            name=peewee.name,
            description=peewee.description,
        )
