"""Model repository protocol.

Extends the base :class:`Repository` with model-specific queries:
filtered listing and full-aggregate retrieval.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

from domain.models.model import Model
from domain.repositories.base import Repository

if TYPE_CHECKING:
    from collections.abc import Sequence

    from domain.models.model_info import ModelInfo
    from dtos import FiltersDto


class ModelRepository(Repository[Model], Protocol):
    """Repository for :class:`~domain.models.model.Model` entities.

    Adds filtered listing and full-aggregate retrieval on top of the
    base CRUD operations.
    """

    def find_filtered(self, filters: FiltersDto) -> Sequence[Model]: ...
    def get_full(self, name: str) -> ModelInfo: ...
