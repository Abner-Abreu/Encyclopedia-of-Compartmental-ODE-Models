"""ModelCompartment repository protocol."""

from typing import Protocol

from domain.models.model_compartment import ModelCompartment
from domain.repositories.base import Repository


class ModelCompartmentRepository(Repository[ModelCompartment], Protocol):
    """Repository for :class:`~domain.models.model_compartment.ModelCompartment` entities."""
