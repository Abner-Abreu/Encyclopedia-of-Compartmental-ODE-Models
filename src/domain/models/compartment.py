"""Domain entity: Compartment.

A model compartment.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Compartment:
    """Represents a model compartment.

    Attributes:
        name: Unique identifier and primary key of the compartment.
    """

    name: str
