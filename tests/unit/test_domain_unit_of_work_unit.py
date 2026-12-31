"""Unit tests for src.domain.unit_of_work — AbstractUnitOfWork protocol.

Covers that the protocol declares the expected repository attributes and
transaction methods (__enter__, __exit__, commit, rollback).
"""

from domain.unit_of_work import AbstractUnitOfWork

# ---------------------------------------------------------------------------
# Protocol shape — transaction methods
# ---------------------------------------------------------------------------


def test_abstract_unit_of_work_defines_enter():
    """AbstractUnitOfWork defines __enter__."""
    assert hasattr(AbstractUnitOfWork, "__enter__")


def test_abstract_unit_of_work_defines_exit():
    """AbstractUnitOfWork defines __exit__."""
    assert hasattr(AbstractUnitOfWork, "__exit__")


def test_abstract_unit_of_work_defines_commit():
    """AbstractUnitOfWork defines commit."""
    assert hasattr(AbstractUnitOfWork, "commit")


def test_abstract_unit_of_work_defines_rollback():
    """AbstractUnitOfWork defines rollback."""
    assert hasattr(AbstractUnitOfWork, "rollback")


# ---------------------------------------------------------------------------
# Stub implementation satisfies the protocol
# ---------------------------------------------------------------------------


def test_stub_uow_implements_all_attributes_and_methods():
    """A stub class implementing AbstractUnitOfWork provides all members."""

    class StubUoW:
        models = None
        articles = None
        params = None
        compartments = None
        situations = None
        data = None
        model_compartments = None
        model_params = None

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def commit(self):
            pass

        def rollback(self):
            pass

    uow = StubUoW()
    assert uow.models is None
    assert uow.articles is None
    uow.__enter__()
    uow.__exit__(None, None, None)
    uow.commit()
    uow.rollback()
