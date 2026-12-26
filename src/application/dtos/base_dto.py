"""Base DTO for all application-layer data transfer objects."""

from dataclasses import dataclass


@dataclass
class BaseDto:
    """Base class for all DTOs.

    Attributes:
        name: The unique identifier or name of the entity.
    """

    name: str
