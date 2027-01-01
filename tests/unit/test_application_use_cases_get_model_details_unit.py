"""Unit tests for src.application.use_cases.get_model_details — GetModelDetailsUseCase.

Covers successful retrieval and NotFoundError propagation.
"""

import pytest

from application.use_cases.get_model_details import GetModelDetailsUseCase
from domain.errors import NotFoundError

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


class _FakeModelInfo:
    def __init__(self, name):
        self.name = name


class _MockModelsRepo:
    def __init__(self, existing=None):
        self._existing = {n: _FakeModelInfo(n) for n in (existing or [])}

    def get_full(self, name):
        if name not in self._existing:
            raise NotFoundError(f"Model '{name}' not found")
        return self._existing[name]


class _MockUoW:
    def __init__(self, existing=None):
        self.models = _MockModelsRepo(existing)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass


@pytest.fixture
def make_uow():
    """Factory for a mocked Unit of Work."""

    def _make_uow(existing=None):
        return _MockUoW(existing=existing)

    return _make_uow


# ---------------------------------------------------------------------------
# Successful retrieval
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("existing", "model_name", "expected_name"),
    [
        pytest.param(["model_01", "model_02"], "model_01", "model_01", id="existing"),
    ],
)
def test_get_model_details_execute(make_uow, existing, model_name, expected_name):
    """GetModelDetailsUseCase returns the model aggregate for an existing name."""
    uow = make_uow(existing=existing)
    use_case = GetModelDetailsUseCase(uow)
    result = use_case.execute(model_name)
    assert result.name == expected_name


# ---------------------------------------------------------------------------
# Not found
# ---------------------------------------------------------------------------


def test_get_model_details_not_found(make_uow):
    """GetModelDetailsUseCase raises NotFoundError for a missing model."""
    uow = make_uow(existing=[])
    use_case = GetModelDetailsUseCase(uow)
    with pytest.raises(NotFoundError, match="not found"):
        use_case.execute("nonexistent")
