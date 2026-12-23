"""Infrastructure database layer: Peewee tables and connection factory.

This package owns all Peewee ORM code.  The :mod:`domain` and
:mod:`application` layers never import Peewee; they depend on the
repository protocols defined in :mod:`domain.repositories`.
"""

from .config import create_database
from .tables import (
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
    "create_database",
]
