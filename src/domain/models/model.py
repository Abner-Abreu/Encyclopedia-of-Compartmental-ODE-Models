"""Domain entity: Model.

A mathematical model in the encyclopedia. Each model has a unique name and
references to an article, situation, and optional data entry.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Model:
    """Represents a mathematical model in the encyclopedia.

    Attributes:
        name: Unique identifier and primary key of the model (case-sensitive).
        situation: Name of the situation associated with the model.
        article: Name of the article associated with the model.
        data: Optional name of the data entry associated with the model.
    """

    name: str
    situation: str
    article: str
    data: str | None = None
