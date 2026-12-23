"""Data repository protocol."""

from __future__ import annotations

from typing import Protocol

from domain.models.data import Data
from domain.repositories.base import Repository


class DataRepository(Repository[Data], Protocol):
    """Repository for :class:`~domain.models.data.Data` entities."""
