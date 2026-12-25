"""Data Transfer Object for Param entities."""

from dataclasses import dataclass

from .base_dto import BaseDto


@dataclass
class ParamDto(BaseDto):
    """Data Transfer Object for Param entities.

    Attributes:
        name: Unique identifier of the param.
    """
