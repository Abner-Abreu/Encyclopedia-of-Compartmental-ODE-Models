"""Unit tests for src.application.use_cases.list_models — ListModelsUseCase.

Covers listing all models and listing with filters via a mocked UoW.
"""

import pytest

from application.use_cases.list_models import ListModelsUseCase

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


class _FakeModel:
    def __init__(self, name):
        self.name = name


class _MockModelsRepo:
    def __init__(self, models=None):
        self._models = models or []
        self.called_with = None

    def find_filtered(self, filters):
        self.called_with = filters
        return list(self._models)


class _MockUoW:
    def __init__(self, models=None):
        self.models = _MockModelsRepo(models)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass


@pytest.fixture
def make_uow():
    """Factory for a mocked Unit of Work."""

    def _make_uow(models=None):
        return _MockUoW(models=models)

    return _make_uow


# ---------------------------------------------------------------------------
# Listing
# ---------------------------------------------------------------------------


def test_list_models_all(make_uow):
    """ListModelsUseCase with no filters returns all models."""
    models = [_FakeModel("m1"), _FakeModel("m2")]
    uow = make_uow(models=models)
    use_case = ListModelsUseCase(uow)
    result = use_case.execute()
    assert len(result) == 2
    assert result[0].name == "m1"
    assert result[1].name == "m2"


def test_list_models_with_filters(make_uow):
    """ListModelsUseCase passes filters through to the repository."""
    from domain.model_filters import ModelFilters

    models = [_FakeModel("m1")]
    uow = make_uow(models=models)
    use_case = ListModelsUseCase(uow)
    filters = ModelFilters(
        name_contains="m",
        parameter_contains=None,
        compartment_contains=None,
        situation_contains=None,
        article_contains=None,
        all_linear=None,
    )
    result = use_case.execute(filters)
    assert len(result) == 1
    assert uow.models.called_with is filters


def test_list_models_empty(make_uow):
    """ListModelsUseCase with no models returns an empty list."""
    uow = make_uow(models=[])
    use_case = ListModelsUseCase(uow)
    result = use_case.execute()
    assert result == []
