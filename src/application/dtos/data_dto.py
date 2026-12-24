"""Data Transfer Object for Data entities."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

from .base_dto import BaseDto


@dataclass
class DataDto(BaseDto):
    """Data Transfer Object for Data entities.

    Attributes:
        name: Unique identifier of the data entry.
        date: Date when the data was obtained.
        place: Place where the data was obtained.
        source: Source of the data set.
    """

    date: date
    place: str
    source: str | None = None
