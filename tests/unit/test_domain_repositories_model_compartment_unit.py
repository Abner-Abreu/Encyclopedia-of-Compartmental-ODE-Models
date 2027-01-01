"""Unit tests for src.domain.repositories.model_compartment_repository — ModelCompartmentRepository protocol.

Covers that it declares the CRUD methods inherited from Repository.
"""

from domain.repositories.model_compartment_repository import (
    ModelCompartmentRepository,
)

# ---------------------------------------------------------------------------
# Protocol shape
# ---------------------------------------------------------------------------


def test_model_compartment_repository_declares_crud_methods():
    """ModelCompartmentRepository declares add, get, list_all, remove, exists."""
    for method in ("add", "get", "list_all", "remove", "exists"):
        assert hasattr(ModelCompartmentRepository, method)
