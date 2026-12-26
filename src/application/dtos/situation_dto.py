"""Data Transfer Object for Situation entities."""

from dataclasses import dataclass

from .base_dto import BaseDto


@dataclass
class SituationDto(BaseDto):
    """Data Transfer Object for Situation entities.

    Attributes:
        name: Unique identifier of the situation.
        description: Description of the situation.
    """

    description: str | None = None
