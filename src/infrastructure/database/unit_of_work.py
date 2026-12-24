"""SQLite Unit of Work implementation.

Wraps :meth:`peewee.SqliteDatabase.atomic` so that every repository
operation performed inside a :class:`SqliteUnitOfWork` block shares a
single transaction.  When the block exits without an exception Peewee
commits automatically; any exception (including an explicit
:meth:`rollback`) rolls the transaction back.

All Peewee access is confined to this module.  The domain and application
layers depend only on the protocols in :mod:`domain.unit_of_work`.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from domain.unit_of_work import AbstractUnitOfWork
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

if TYPE_CHECKING:
    from typing import Self

    from peewee import SqliteDatabase


class SqliteUnitOfWork(AbstractUnitOfWork):
    """Peewee-backed Unit of Work.

    Args:
        database: The Peewee database to run the transaction against.
            The repository table classes are bound to this database.
    """

    def __init__(self, database: SqliteDatabase) -> None:
        self._database = database
        self._atomic = None
        self._opened_connection = False

        self.models = SqliteModelRepository()
        self.articles = SqliteArticleRepository()
        self.params = SqliteParamRepository()
        self.compartments = SqliteCompartmentRepository()
        self.situations = SqliteSituationRepository()
        self.data = SqliteDataRepository()
        self.model_compartments = SqliteModelCompartmentRepository()
        self.model_params = SqliteModelParamRepository()

    def __enter__(self) -> Self:
        self._opened_connection = self._database.is_closed()
        if self._opened_connection:
            self._database.connect()
        self._atomic = self._database.atomic()
        self._atomic.__enter__()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if self._atomic is not None:
            self._atomic.__exit__(exc_type, exc_val, exc_tb)
            self._atomic = None
        if self._opened_connection and not self._database.is_closed():
            self._database.close()

    def commit(self) -> None:
        """Mark the transaction as committed.

        Peewee's :meth:`atomic` commits automatically when the context
        exits without an exception, so this is a no-op kept for API
        symmetry with :meth:`rollback`.
        """
        pass

    def rollback(self) -> None:
        """Roll the transaction back.

        Raising inside the atomic block causes Peewee to roll the
        transaction back when the context exits.
        """
        raise RuntimeError("Unit of Work rollback requested")
