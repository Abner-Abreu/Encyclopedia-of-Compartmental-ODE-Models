"""Unit tests for src.domain.repositories.model_repository — ModelRepository protocol.

Covers that it declares the CRUD methods plus model-specific queries
(find_filtered, get_full).
"""

from domain.repositories.model_repository import ModelRepository

# ---------------------------------------------------------------------------
# Protocol shape
# ---------------------------------------------------------------------------


def test_model_repository_declares_crud_methods():
    """ModelRepository declares add, get, list_all, remove, exists."""
    for method in ("add", "get", "list_all", "remove", "exists"):
        assert hasattr(ModelRepository, method)


def test_model_repository_declares_find_filtered():
    """ModelRepository declares find_filtered."""
    assert hasattr(ModelRepository, "find_filtered")


def test_model_repository_declares_get_full():
    """ModelRepository declares get_full."""
    assert hasattr(ModelRepository, "get_full")
