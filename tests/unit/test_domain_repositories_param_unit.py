"""Unit tests for src.domain.repositories.param_repository — ParamRepository protocol.

Covers that it declares the CRUD methods inherited from Repository.
"""

from domain.repositories.param_repository import ParamRepository

# ---------------------------------------------------------------------------
# Protocol shape
# ---------------------------------------------------------------------------


def test_param_repository_declares_crud_methods():
    """ParamRepository declares add, get, list_all, remove, exists."""
    for method in ("add", "get", "list_all", "remove", "exists"):
        assert hasattr(ParamRepository, method)
