"""Unit tests for src.application.use_cases.import_models — ImportModelsUseCase.

Covers importing valid models, skipping duplicates, handling invalid models,
and missing "models" key.
"""

import pytest

from application.use_cases.import_models import ImportModelsUseCase
from domain.errors import DuplicateError

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


class _MockCreateModelUseCase:
    def __init__(self, results=None, raise_duplicate=False, raise_error=False):
        self._results = results or []
        self._raise_duplicate = raise_duplicate
        self._raise_error = raise_error
        self.call_count = 0

    def execute(self, model_info):
        self.call_count += 1
        if self._raise_duplicate:
            raise DuplicateError("already exists", error_code="DUPLICATE")
        if self._raise_error:
            raise RuntimeError("unexpected")
        return self._results.pop(0) if self._results else True


class _MockRepo:
    """In-memory repository stub for unit tests."""

    def __init__(self, raise_on_add=False, raise_on_get_or_create=False):
        self._store = {}
        self.added = []
        self._raise_on_add = raise_on_add
        self._raise_on_get_or_create = raise_on_get_or_create

    def _key(self, entity):
        return getattr(entity, "name", id(entity))

    def get_or_create(self, entity):
        if self._raise_on_get_or_create:
            raise RuntimeError("get_or_create failed")
        key = self._key(entity)
        if key in self._store:
            return self._store[key]
        self._store[key] = entity
        return entity

    def add(self, entity):
        if self._raise_on_add:
            raise DuplicateError("already exists", error_code="DUPLICATE")
        self.added.append(entity)
        self._store[self._key(entity)] = entity

    def exists(self, id):
        return id in self._store


class _MockUoW:
    def __init__(self, raise_on_add=False, **kwargs):
        self.create_model = _MockCreateModelUseCase(**kwargs)
        self.articles = _MockRepo()
        self.situations = _MockRepo()
        self.data = _MockRepo()
        self.compartments = _MockRepo()
        self.params = _MockRepo()
        self.models = _MockRepo(raise_on_add=raise_on_add)
        self.model_compartments = _MockRepo()
        self.model_params = _MockRepo()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def commit(self):
        pass

    def rollback(self):
        pass


@pytest.fixture
def make_uow():
    """Factory for a mocked Unit of Work."""

    def _make_uow(**kwargs):
        return _MockUoW(**kwargs)

    return _make_uow


# ---------------------------------------------------------------------------
# Import
# ---------------------------------------------------------------------------


def test_import_models_no_models_key(make_uow):
    """ImportModelsUseCase returns empty result when data has no 'models' key."""
    uow = make_uow()
    use_case = ImportModelsUseCase(uow)
    result = use_case.execute({"other": "stuff"})
    assert result.total == 0
    assert result.inserted == 0
    assert result.duplicated == 0
    assert result.invalid == 0


def test_import_models_all_valid(make_uow):
    """ImportModelsUseCase inserts all valid models."""
    uow = make_uow()
    data = {
        "models": [
            {
                "name": "model_alpha_01",
                "situation": {"name": "sit_alpha_01"},
                "article": {"name": "art_alpha_01", "author": "Author One", "date": "2024-01-01"},
                "compartments": [{"name": "comp_alpha_01", "expression": "dx"}],
                "params": [{"name": "param_alpha_01", "symbol": "s", "meaning": "m"}],
            },
            {
                "name": "model_beta_01",
                "situation": {"name": "sit_beta_01"},
                "article": {"name": "art_beta_01", "author": "Author Two", "date": "2024-01-01"},
                "compartments": [{"name": "comp_beta_01", "expression": "dy"}],
                "params": [{"name": "param_beta_01", "symbol": "g", "meaning": "n"}],
            },
        ]
    }
    use_case = ImportModelsUseCase(uow)
    result = use_case.execute(data)
    assert result.total == 2
    assert result.inserted == 2
    assert result.duplicated == 0
    assert result.invalid == 0


def test_import_models_duplicate(make_uow):
    """ImportModelsUseCase counts duplicates and continues with other models."""
    uow = make_uow(raise_on_add=True)
    data = {
        "models": [
            {
                "name": "model_alpha_01",
                "situation": {"name": "sit_alpha_01"},
                "article": {"name": "art_alpha_01", "author": "Author One", "date": "2024-01-01"},
                "compartments": [{"name": "comp_alpha_01", "expression": "dx"}],
                "params": [{"name": "param_alpha_01", "symbol": "s", "meaning": "m"}],
            },
        ]
    }
    use_case = ImportModelsUseCase(uow)
    result = use_case.execute(data)
    assert result.total == 1
    assert result.inserted == 0
    assert result.duplicated == 1
    assert result.invalid == 0


def test_import_models_invalid(make_uow):
    """ImportModelsUseCase counts invalid models and continues."""
    uow = make_uow()
    data = {
        "models": [
            {
                "name": "",  # empty name fails validation
                "situation": {"name": "sit_alpha_01"},
                "article": {"name": "art_alpha_01", "author": "Author One", "date": "2024-01-01"},
                "compartments": [{"name": "comp_alpha_01", "expression": "dx"}],
                "params": [{"name": "param_alpha_01", "symbol": "s", "meaning": "m"}],
            },
        ]
    }
    use_case = ImportModelsUseCase(uow)
    result = use_case.execute(data)
    assert result.total == 1
    assert result.inserted == 0
    assert result.duplicated == 0
    assert result.invalid == 1


def test_import_models_import_result_properties(make_uow):
    """ImportResult properties reflect the counts."""
    uow = make_uow()
    data = {
        "models": [
            {
                "name": "model_alpha_01",
                "situation": {"name": "sit_alpha_01"},
                "article": {"name": "art_alpha_01", "author": "Author One", "date": "2024-01-01"},
                "compartments": [{"name": "comp_alpha_01", "expression": "dx"}],
                "params": [{"name": "param_alpha_01", "symbol": "s", "meaning": "m"}],
            },
        ]
    }
    use_case = ImportModelsUseCase(uow)
    result = use_case.execute(data)
    assert result.success is True
    assert result.inserted_names == ["model_alpha_01"]
