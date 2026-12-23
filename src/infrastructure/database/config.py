"""Database connection factory.

Replaces the old import-time ``database_config.py`` singleton that
performed filesystem I/O (``mkdir``) at import time and held a global
``SqliteDatabase`` instance.

:func:`create_database` builds a fresh :class:`peewee.SqliteDatabase`
bound to a given path (or an in-memory database when ``path`` is
``None``), with no side effects at import time.  A module-level
:data:`db` default instance is provided so that transitional code and
tests that import ``database.database_config.db`` keep working; new code
should obtain a database via :func:`create_database` and the Unit of
Work (see :mod:`infrastructure.database.unit_of_work`).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from peewee import SqliteDatabase
from platformdirs import user_documents_path

if TYPE_CHECKING:
    from pathlib import Path

APP_NAME = "Encyclopedia Of Compartmental ODE Models"
DEFAULT_DB_FILENAME = "encyclopedia.db"
DEFAULT_DB_PATH = user_documents_path() / APP_NAME / DEFAULT_DB_FILENAME


def create_database(db_path: str | Path | None = None) -> SqliteDatabase:
    """Create and configure a Peewee database instance.

    Args:
        db_path: Path to the SQLite database file.  When ``None`` an
            in-memory database is used (useful for tests).

    Returns:
        A configured :class:`peewee.SqliteDatabase` instance, not yet
        connected.  The caller is responsible for connecting and
        creating tables (typically via the Unit of Work).
    """
    path = ":memory:" if db_path is None else str(db_path)
    return SqliteDatabase(
        path,
        pragmas={
            "journal_mode": "wal",
            "cache_size": -64000,
            "foreign_keys": 1,
            "ignore_check_constraints": 0,
        },
    )


# Default database instance shared by the temporary ``database`` shim.
# Constructing a SqliteDatabase performs no filesystem I/O (the file is
# only opened on :meth:`connect`), so importing this module has no
# import-time side effects.
db = create_database(DEFAULT_DB_PATH)

__all__ = [
    "APP_NAME",
    "DEFAULT_DB_FILENAME",
    "DEFAULT_DB_PATH",
    "create_database",
    "db",
]
