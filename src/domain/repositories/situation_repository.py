"""Situation repository protocol."""

from typing import Protocol

from domain.models.situation import Situation
from domain.repositories.base import Repository


class SituationRepository(Repository[Situation], Protocol):
    """Repository for :class:`~domain.models.situation.Situation` entities."""
