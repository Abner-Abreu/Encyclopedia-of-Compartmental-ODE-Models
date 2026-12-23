"""Backwards-compatible re-export of the default database instance.

Kept temporarily so existing tests and code that do
``from database.database_config import db`` continue to work.  The
:data:`db` object is the same instance exposed by
:mod:`infrastructure.database.config`, so the temporary
``database/__init__.py`` shim, this module, and the service layer all
share a single Peewee connection.

New code should use :func:`infrastructure.database.config.create_database`
and the Unit of Work instead of this module.
"""

from infrastructure.database.config import db

__all__ = ["db"]
