"""Domain entity: Article.

A scientific article referenced in the encyclopedia.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date


@dataclass(frozen=True)
class Article:
    """Represents a scientific article referenced in the encyclopedia.

    Attributes:
        name: Unique identifier and primary key of the article.
        author: Full name of the article's author.
        date: Publication date of the article.
    """

    name: str
    author: str
    date: date
