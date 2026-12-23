"""Domain entity aggregate: ModelInfo.

Assembles a complete model with all of its related entities: compartments,
parameters (with metadata), situation, article, and optional data.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from domain.models.article import Article
    from domain.models.data import Data
    from domain.models.model_compartment import ModelCompartment
    from domain.models.model_param import ModelParam
    from domain.models.situation import Situation


@dataclass(frozen=True)
class ModelInfo:
    """Aggregates a complete model with all related entities.

    Attributes:
        name: Unique identifier of the model.
        compartments: Compartments associated with the model, with expressions.
        params: Parameters associated with the model, with metadata.
        situation: Situation associated with the model.
        article: Article associated with the model.
        data: Optional data entry associated with the model.
    """

    name: str
    compartments: list[ModelCompartment]
    params: list[ModelParam]
    situation: Situation
    article: Article
    data: Data | None = None
