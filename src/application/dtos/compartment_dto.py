"""Data Transfer Object for Compartment entities."""

from dataclasses import dataclass

from .base_dto import BaseDto


@dataclass
class CompartmentDto(BaseDto):
    """Data Transfer Object for Compartment entities.

    Attributes:
        name: Unique identifier of the compartment.
        expression: Mathematical expression of the compartment.
    """

    expression: str
