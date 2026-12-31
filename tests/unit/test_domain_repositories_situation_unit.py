"""Unit tests for src.domain.repositories.situation_repository — SituationRepository protocol.

Covers that it declares the CRUD methods inherited from Repository.
"""

from domain.repositories.situation_repository import SituationRepository

# ---------------------------------------------------------------------------
# Protocol shape
# ---------------------------------------------------------------------------


def test_situation_repository_declares_crud_methods():
    """SituationRepository declares add, get, list_all, remove, exists."""
    for method in ("add", "get", "list_all", "remove", "exists"):
        assert hasattr(SituationRepository, method)
