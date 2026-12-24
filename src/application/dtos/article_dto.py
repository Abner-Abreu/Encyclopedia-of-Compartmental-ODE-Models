"""Data Transfer Object for Article entities."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

from .base_dto import BaseDto


@dataclass
class ArticleDto(BaseDto):
    """Data Transfer Object for Article entities.

    Attributes:
        name: Unique identifier of the article.
        author: Full name of the article's author.
        date: Publication date of the article.
    """

    author: str
    date: date
