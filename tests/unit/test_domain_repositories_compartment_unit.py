"""Unit tests for src.domain.repositories.compartment_repository — CompartmentRepository protocol.

Covers that it declares the CRUD methods inherited from Repository.
"""

from domain.repositories.compartment_repository import CompartmentRepository

# ---------------------------------------------------------------------------
# Protocol shape
# ---------------------------------------------------------------------------


def test_compartment_repository_declares_crud_methods():
    """CompartmentRepository declares add, get, list_all, remove, exists."""
    for method in ("add", "get", "list_all", "remove", "exists"):
        assert hasattr(CompartmentRepository, method)
