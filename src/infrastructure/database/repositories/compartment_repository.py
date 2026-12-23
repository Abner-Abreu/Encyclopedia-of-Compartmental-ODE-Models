"""SQLite repository for :class:`~domain.models.compartment.Compartment` entities."""

from __future__ import annotations

from domain.models.compartment import Compartment as DomainCompartment
from domain.repositories.compartment_repository import CompartmentRepository
from infrastructure.database.tables import Compartment as PeeweeCompartment

from .base import SqliteRepository


class SqliteCompartmentRepository(SqliteRepository[DomainCompartment], CompartmentRepository):
    """Peewee-backed repository for Compartment domain entities."""

    def __init__(self) -> None:
        super().__init__(PeeweeCompartment)

    # ------------------------------------------------------------------
    # Conversion
    # ------------------------------------------------------------------

    def _to_peewee(self, entity: DomainCompartment) -> PeeweeCompartment:
        return PeeweeCompartment(name=entity.name)

    def _to_domain(self, peewee: PeeweeCompartment) -> DomainCompartment:
        return DomainCompartment(name=peewee.name)
