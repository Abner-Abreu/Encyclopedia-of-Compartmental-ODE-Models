"""Base Peewee repository implementation.

Provides :class:`SqliteRepository[T]`, a generic base that implements the
domain :class:`~domain.repositories.base.Repository` protocol using Peewee.
Concrete repositories subclass this and supply the entity <-> Peewee model
conversion via :meth:`_to_peewee` and :meth:`_to_domain`.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, TypeVar

from domain.errors import DuplicateError, NotFoundError

if TYPE_CHECKING:
    from peewee import Model as PeeweeModel

T = TypeVar("T")


class SqliteRepository[T]:
    """Base Peewee-backed repository.

    Subclasses must implement :meth:`_to_peewee` and :meth:`_to_domain`
    to convert between domain entities and Peewee model instances.
    """

    def __init__(self, peewee_model: type[PeeweeModel]) -> None:
        self._peewee_model = peewee_model

    # ------------------------------------------------------------------
    # Conversion hooks (subclass responsibility)
    # ------------------------------------------------------------------

    def _to_peewee(self, entity: T) -> PeeweeModel:
        """Convert a domain entity to a Peewee model instance (unsaved)."""
        raise NotImplementedError

    def _to_domain(self, peewee_model: PeeweeModel) -> T:
        """Convert a Peewee model instance to a domain entity."""
        raise NotImplementedError

    # ------------------------------------------------------------------
    # Repository protocol
    # ------------------------------------------------------------------

    def add(self, entity: T) -> T:
        """Insert ``entity`` and return it.

        Raises:
            DuplicateError: if an entity with the same key already exists.
        """
        from peewee import IntegrityError

        try:
            peewee = self._to_peewee(entity)
            peewee.save(force_insert=True)
        except IntegrityError as exc:
            raise DuplicateError(
                f"{self._peewee_model.__name__} already exists",
                error_code="DUPLICATE",
            ) from exc
        return entity

    def get_or_create(self, entity: T) -> T:
        """Return ``entity`` if it already exists, otherwise insert it.

        Unlike :meth:`add`, this never raises :class:`DuplicateError`:
        when an entity with the same key already exists it is returned as
        is, and when it does not exist it is created and returned.

        Args:
            entity: The domain entity to retrieve or create. Its ``name``
                attribute is used as the lookup key.

        Returns:
            The existing or newly created domain entity.
        """
        try:
            return self.get(entity.name)
        except NotFoundError:
            return self.add(entity)

    def get(self, id: str) -> T:
        """Return the domain entity with the given id.

        Raises:
            NotFoundError: if no entity matches ``id``.
        """
        from peewee import DoesNotExist

        try:
            peewee = self._peewee_model.get_by_id(id)
        except DoesNotExist:
            raise NotFoundError(
                f"{self._peewee_model.__name__} with id '{id}' not found",
                error_code="NOT_FOUND",
            ) from None
        return self._to_domain(peewee)

    def list_all(self) -> list[T]:
        """Return all domain entities, ordered by primary key."""
        return [self._to_domain(m) for m in self._peewee_model.select()]

    def remove(self, id: str) -> None:
        """Remove the entity with the given id.

        Raises:
            NotFoundError: if no entity matches ``id``.
        """
        from peewee import DoesNotExist

        try:
            self._peewee_model.get_by_id(id).delete_instance()
        except DoesNotExist:
            raise NotFoundError(
                f"{self._peewee_model.__name__} with id '{id}' not found",
                error_code="NOT_FOUND",
            ) from None

    def exists(self, id: str) -> bool:
        """Return ``True`` if an entity with the given id exists."""
        return (
            self._peewee_model.select()
            .where(
                self._peewee_model.name == id  # type: ignore[attr-defined]
            )
            .exists()
        )
