"""Compartment repository protocol."""

from __future__ import annotations

from typing import Protocol

from domain.models.compartment import Compartment
from domain.repositories.base import Repository


class CompartmentRepository(Repository[Compartment], Protocol):
    """Repository for :class:`~domain.models.compartment.Compartment` entities."""
