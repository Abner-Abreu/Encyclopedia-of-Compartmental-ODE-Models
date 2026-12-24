"""Param repository protocol."""

from typing import Protocol

from domain.models.param import Param
from domain.repositories.base import Repository


class ParamRepository(Repository[Param], Protocol):
    """Repository for :class:`~domain.models.param.Param` entities."""
