"""Data Transfer Object for Model entities."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from .base_dto import BaseDto

if TYPE_CHECKING:
    from .article_dto import ArticleDto
    from .data_dto import DataDto
    from .situation_dto import SituationDto


@dataclass
class ModelDto(BaseDto):
    """Data Transfer Object for Model entities.

    Attributes:
        name: Unique identifier of the model (inherited from
            :class:`BaseDto`).
        situation: DTO of the situation associated with the model.
        article: DTO of the article associated with the model.
        data: Optional DTO of the data entry associated with the model.
    """

    situation: SituationDto
    article: ArticleDto
    data: DataDto | None = None
