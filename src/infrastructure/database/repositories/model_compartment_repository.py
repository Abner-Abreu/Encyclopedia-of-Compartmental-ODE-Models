"""SQLite repository for :class:`~domain.models.model_compartment.ModelCompartment` entities.

This is a junction table (composite primary key: model + compartment), so
the base single-ID CRUD methods are overridden to work with a model name
and compartment name pair.
"""

from __future__ import annotations

from domain.models.model_compartment import ModelCompartment as DomainModelCompartment
from domain.repositories.model_compartment_repository import ModelCompartmentRepository
from infrastructure.database.tables import Compartment as PeeweeCompartment
from infrastructure.database.tables import ModelCompartment as PeeweeModelCompartment

from .base import SqliteRepository


class SqliteModelCompartmentRepository(
    SqliteRepository[DomainModelCompartment], ModelCompartmentRepository
):
    """Peewee-backed repository for ModelCompartment junction entities."""

    def __init__(self) -> None:
        super().__init__(PeeweeModelCompartment)

    # ------------------------------------------------------------------
    # Conversion
    # ------------------------------------------------------------------

    def _to_peewee(self, entity: DomainModelCompartment) -> PeeweeModelCompartment:
        return PeeweeModelCompartment(
            model=entity.model,
            compartment=entity.compartment,
            expression=entity.expression,
        )

    def _to_domain(self, peewee: PeeweeModelCompartment) -> DomainModelCompartment:
        return DomainModelCompartment(
            model=peewee.model,
            compartment=peewee.compartment,
            expression=peewee.expression,
        )

    # ------------------------------------------------------------------
    # Composite-key overrides (base uses single-string id)
    # ------------------------------------------------------------------

    def get(self, id: str) -> DomainModelCompartment:
        """Retrieve a relationship by model name.

        For junction tables ``id`` is interpreted as the model name;
        returns the first relationship found for that model.
        """
        from peewee import DoesNotExist

        try:
            peewee = PeeweeModelCompartment.select().where(PeeweeModelCompartment.model == id).get()
        except DoesNotExist:
            from domain.errors import NotFoundError

            raise NotFoundError(
                f"ModelCompartment for model '{id}' not found",
                error_code="NOT_FOUND",
            ) from None
        return self._to_domain(peewee)

    def remove(self, id: str) -> None:
        """Remove all relationships for the given model name."""
        PeeweeModelCompartment.delete().where(PeeweeModelCompartment.model == id).execute()

    def exists(self, id: str) -> bool:
        return (
            PeeweeModelCompartment.select()
            .where(
                PeeweeModelCompartment.model == id  # type: ignore[attr-defined]
            )
            .exists()
        )

    # ------------------------------------------------------------------
    # Junction-specific operations
    # ------------------------------------------------------------------

    def get_by_model(self, model_name: str) -> list[DomainModelCompartment]:
        """Return all compartment relationships for a model, joined with
        compartment names so expressions are resolvable."""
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

    def add_relationship(
        self,
        model: str,
        compartment: str,
        expression: str,
    ) -> DomainModelCompartment:
        """Create a model <-> compartment relationship."""
        from peewee import IntegrityError

        try:
            peewee = PeeweeModelCompartment.create(
                model=model,
                compartment=compartment,
                expression=expression,
            )
        except IntegrityError as exc:
            from domain.errors import DuplicateError

            raise DuplicateError(
                f"ModelCompartment {model}/{compartment} already exists",
                error_code="DUPLICATE",
            ) from exc
        return self._to_domain(peewee)

    def remove_relationship(self, model: str, compartment: str) -> None:
        """Remove a single model <-> compartment relationship."""
        from peewee import DoesNotExist

        try:
            (
                PeeweeModelCompartment.delete()
                .where(
                    (PeeweeModelCompartment.model == model)
                    & (PeeweeModelCompartment.compartment == compartment)
                )
                .execute()
            )
        except DoesNotExist:
            from domain.errors import NotFoundError

            raise NotFoundError(
                f"ModelCompartment {model}/{compartment} not found",
                error_code="NOT_FOUND",
            ) from None
