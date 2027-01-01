"""Unit tests for src.domain.repositories.data_repository — DataRepository protocol.

Covers that it declares the CRUD methods inherited from Repository.
"""

from domain.repositories.data_repository import DataRepository

# ---------------------------------------------------------------------------
# Protocol shape
# ---------------------------------------------------------------------------


def test_data_repository_declares_crud_methods():
    """DataRepository declares add, get, list_all, remove, exists."""
    for method in ("add", "get", "list_all", "remove", "exists"):
        assert hasattr(DataRepository, method)
