"""Base repository protocol.

Defines the standard CRUD interface that every repository implementation
must follow. Lives in the domain layer and knows nothing about Peewee or
any other persistence technology.
"""

from typing import Protocol, TypeVar

T = TypeVar("T")


class Repository(Protocol[T]):
    """Repository abstraction for a domain aggregate root or entity.

    All repositories implement this protocol. Concrete implementations
    live in the infrastructure layer.
    """

    def add(self, entity: T) -> T: ...
    def get(self, id: str) -> T: ...
    def list_all(self) -> list[T]: ...
    def remove(self, id: str) -> None: ...
    def exists(self, id: str) -> bool: ...
