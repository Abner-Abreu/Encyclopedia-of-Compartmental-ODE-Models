"""ModelParam repository protocol."""

from typing import Protocol

from domain.models.model_param import ModelParam
from domain.repositories.base import Repository


class ModelParamRepository(Repository[ModelParam], Protocol):
    """Repository for :class:`~domain.models.model_param.ModelParam` entities."""
