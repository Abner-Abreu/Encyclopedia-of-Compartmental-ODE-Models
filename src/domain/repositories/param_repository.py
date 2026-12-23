"""Param repository protocol."""

from __future__ import annotations

from typing import Protocol

from domain.models.param import Param
from domain.repositories.base import Repository


class ParamRepository(Repository[Param], Protocol):
    """Repository for :class:`~domain.models.param.Param` entities."""
