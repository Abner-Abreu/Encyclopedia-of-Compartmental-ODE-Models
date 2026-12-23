"""Domain entity: Data.

Experimental data associated with a model.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date


@dataclass(frozen=True)
class Data:
    """Represents experimental data associated with a model.

    Attributes:
        name: Unique identifier and primary key of the data entry.
        place: Place where the data was obtained.
        date: Date when the data was obtained.
        source: Source of the data set, can be a URL or similar.
    """

    name: str
    place: str
    date: date
    source: str | None = None
