"""Domain entity: Param.

A model parameter.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Param:
    """Represents a model parameter.

    Attributes:
        name: Unique identifier and primary key of the parameter.
    """

    name: str
