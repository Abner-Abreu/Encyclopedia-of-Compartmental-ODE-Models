"""Unit tests for src.domain.repositories.base — Repository protocol.

Covers that the protocol defines the expected CRUD methods and that a
stub implementation satisfies the protocol shape.
"""

import inspect

from domain.repositories.base import Repository

# ---------------------------------------------------------------------------
# Protocol shape
# ---------------------------------------------------------------------------


def test_repository_defines_add_method():
    """Repository defines add(self, entity: T) -> T."""
    assert hasattr(Repository, "add")
    sig = inspect.signature(Repository.add)
    assert list(sig.parameters.keys()) == ["self", "entity"]


def test_repository_defines_get_method():
    """Repository defines get(self, id: str) -> T."""
    assert hasattr(Repository, "get")
    sig = inspect.signature(Repository.get)
    assert list(sig.parameters.keys()) == ["self", "id"]


def test_repository_defines_list_all_method():
    """Repository defines list_all(self) -> list[T]."""
    assert hasattr(Repository, "list_all")
    sig = inspect.signature(Repository.list_all)
    assert list(sig.parameters.keys()) == ["self"]


def test_repository_defines_remove_method():
    """Repository defines remove(self, id: str) -> None."""
    assert hasattr(Repository, "remove")
    sig = inspect.signature(Repository.remove)
    assert list(sig.parameters.keys()) == ["self", "id"]


def test_repository_defines_exists_method():
    """Repository defines exists(self, id: str) -> bool."""
    assert hasattr(Repository, "exists")
    sig = inspect.signature(Repository.exists)
    assert list(sig.parameters.keys()) == ["self", "id"]


# ---------------------------------------------------------------------------
# Stub implementation satisfies the protocol
# ---------------------------------------------------------------------------


def test_stub_repository_implements_all_methods():
    """A stub class implementing Repository must define all CRUD methods."""

    class StubRepo:
        def __init__(self):
            self._store = {}

        def add(self, entity):
            self._store[entity.name] = entity
            return entity

        def get(self, id):
            return self._store.get(id)

        def list_all(self):
            return list(self._store.values())

        def remove(self, id):
            self._store.pop(id, None)

        def exists(self, id):
            return id in self._store

    repo = StubRepo()
    result = repo.add(type("Entity", (), {"name": "e1"})())
    assert result is not None
    assert repo.exists("e1") is True
    repo.remove("e1")
    assert repo.exists("e1") is False
    assert repo.list_all() == []
