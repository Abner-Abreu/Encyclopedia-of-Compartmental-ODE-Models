"""Domain entity: Situation.

A model situation (case of use).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Situation:
    """Represents a model situation (case of use).

    Attributes:
        name: Unique identifier and primary key of the situation.
        description: Small description of the situation.
    """

    name: str
    description: str | None = None
