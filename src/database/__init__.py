"""Backwards-compatibility shim over :mod:`infrastructure.database.tables`.

This module is temporary (Phase 4).  It re-exports the Peewee table
classes and the default database connection so that existing code
(services, CLI config, scripts) keeps working while migration to the
new infrastructure layer proceeds.

:data:`db` is the same instance exposed by
:mod:`infrastructure.database.config`, so the shim, ``database_config``,
and the service layer all share a single Peewee connection.

All new code should import tables from
``infrastructure.database.tables`` and build a database via
``infrastructure.database.config.create_database`` instead.
"""

from infrastructure.database.config import db
from infrastructure.database.tables import (
    Article,
    BaseModel,
    Compartment,
    Data,
    Model,
    ModelCompartment,
    ModelParam,
    Param,
    Situation,
)


def init_db():
    """Initialize the connection and create tables (idempotent).

    Kept for backwards compatibility; new code should use the Unit of
    Work from :mod:`infrastructure.database.unit_of_work` instead.
    """
    if db.is_closed():
        db.connect()
    db.create_tables(
        [
            Model,
            Compartment,
            Param,
            Article,
            Situation,
            Data,
            ModelCompartment,
            ModelParam,
        ]
    )
    return db


__all__ = [
    "Article",
    "BaseModel",
    "Compartment",
    "Data",
    "Model",
    "ModelCompartment",
    "ModelParam",
    "Param",
    "Situation",
    "db",
    "init_db",
]
