"""Unit tests for src.domain.repositories.article_repository — ArticleRepository protocol.

Covers that it declares the CRUD methods inherited from Repository.
"""

from domain.repositories.article_repository import ArticleRepository

# ---------------------------------------------------------------------------
# Protocol shape
# ---------------------------------------------------------------------------


def test_article_repository_declares_crud_methods():
    """ArticleRepository declares add, get, list_all, remove, exists."""
    for method in ("add", "get", "list_all", "remove", "exists"):
        assert hasattr(ArticleRepository, method)
