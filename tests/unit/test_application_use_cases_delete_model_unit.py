"""Unit tests for src.application.use_cases.delete_model — DeleteModelUseCase.

Covers successful deletion, non-existent model (returns False), and
transaction commit on success.
"""

import pytest

from application.use_cases.delete_model import DeleteModelUseCase

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


class _MockModelsRepo:
    def __init__(self, existing=None):
        self._existing = set(existing or [])
        self.removed = []
        self.committed = False

    def exists(self, id):
        return id in self._existing

    def remove(self, id):
        self.removed.append(id)
        self._existing.discard(id)


class _MockUoW:
    def __init__(self, existing=None):
        self.models = _MockModelsRepo(existing)
        self.model_compartments = _MockModelsRepo()
        self.model_params = _MockModelsRepo()
        self.committed = False

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def commit(self):
        self.committed = True

    def rollback(self):
        pass


@pytest.fixture
def make_uow():
    """Factory for a mocked Unit of Work."""

    def _make_uow(existing=None):
        return _MockUoW(existing=existing)

    return _make_uow


# ---------------------------------------------------------------------------
# Successful deletion
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("existing", "model_name", "expected_deleted"),
    [
        pytest.param(["model_01", "model_02"], "model_01", True, id="existing_model"),
        pytest.param(["model_01"], "nonexistent", False, id="missing_model"),
    ],
)
def test_delete_model_execute(make_uow, existing, model_name, expected_deleted):
    """DeleteModelUseCase returns True when deleted, False when not found."""
    uow = make_uow(existing=existing)
    use_case = DeleteModelUseCase(uow)
    result = use_case.execute(model_name)
    assert result is expected_deleted


def test_delete_model_removes_relationships(make_uow):
    """DeleteModelUseCase removes model_compartments and model_params rows."""
    uow = make_uow(existing=["model_01"])
    use_case = DeleteModelUseCase(uow)
    use_case.execute("model_01")
    assert "model_01" in uow.model_compartments.removed
    assert "model_01" in uow.model_params.removed


def test_delete_model_commits(make_uow):
    """DeleteModelUseCase commits the transaction on success."""
    uow = make_uow(existing=["model_01"])
    use_case = DeleteModelUseCase(uow)
    use_case.execute("model_01")
    assert uow.committed is True


def test_delete_model_does_not_commit_when_not_found(make_uow):
    """DeleteModelUseCase does not commit when the model does not exist."""
    uow = make_uow(existing=[])
    use_case = DeleteModelUseCase(uow)
    use_case.execute("nonexistent")
    assert uow.committed is False
