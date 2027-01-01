"""Unit tests for src.domain.repositories.model_param_repository — ModelParamRepository protocol.

Covers that it declares the CRUD methods inherited from Repository.
"""

from domain.repositories.model_param_repository import ModelParamRepository

# ---------------------------------------------------------------------------
# Protocol shape
# ---------------------------------------------------------------------------


def test_model_param_repository_declares_crud_methods():
    """ModelParamRepository declares add, get, list_all, remove, exists."""
    for method in ("add", "get", "list_all", "remove", "exists"):
        assert hasattr(ModelParamRepository, method)
