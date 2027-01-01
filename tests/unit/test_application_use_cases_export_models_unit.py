"""Unit tests for src.application.use_cases.export_models — ExportModelsUseCase.

Covers exporting all models, exporting a subset, and handling missing models
with warnings.
"""

import pytest

from application.use_cases.export_models import ExportModelsUseCase

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


class _FakeModelInfo:
    def __init__(self, name):
        self.name = name


class _MockModelsRepo:
    def __init__(self, models=None, existing=None):
        self._models = models or []
        self._existing = existing or []
        self.called_with = None

    def find_filtered(self, filters):
        self.called_with = filters
        return [m for m in self._models if m.name in self._existing]

    def get_full(self, name):
        if name not in self._existing:
            from domain.errors import NotFoundError

            raise NotFoundError(f"Model '{name}' not found")
        return _FakeModelInfo(name=name)


class _MockUoW:
    def __init__(self, models=None, existing=None):
        self.models = _MockModelsRepo(models, existing)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass


@pytest.fixture
def make_uow():
    """Factory for a mocked Unit of Work."""

    def _make_uow(models=None, existing=None):
        return _MockUoW(models=models, existing=existing)

    return _make_uow


# ---------------------------------------------------------------------------
# Export all
# ---------------------------------------------------------------------------


def test_export_models_all(make_uow):
    """ExportModelsUseCase with no names exports all existing models."""
    models = [_FakeModelInfo("m1"), _FakeModelInfo("m2")]
    uow = make_uow(models=models, existing=["m1", "m2"])
    use_case = ExportModelsUseCase(uow)
    result = use_case.execute()
    assert result.count == 2
    assert result.success is True
    assert result.warnings == []


def test_export_models_empty(make_uow):
    """ExportModelsUseCase with no models returns empty result."""
    uow = make_uow(models=[], existing=[])
    use_case = ExportModelsUseCase(uow)
    result = use_case.execute()
    assert result.count == 0
    assert result.success is True  # no warnings means success


# ---------------------------------------------------------------------------
# Export subset
# ---------------------------------------------------------------------------


def test_export_models_subset(make_uow):
    """ExportModelsUseCase with names exports only those models."""
    models = [_FakeModelInfo("m1"), _FakeModelInfo("m2"), _FakeModelInfo("m3")]
    uow = make_uow(models=models, existing=["m1", "m2", "m3"])
    use_case = ExportModelsUseCase(uow)
    result = use_case.execute(names=["m1", "m3"])
    assert result.count == 2
    assert result.success is True
    names = [m.name for m in result.models]
    assert "m1" in names
    assert "m3" in names


# ---------------------------------------------------------------------------
# Missing models produce warnings
# ---------------------------------------------------------------------------


def test_export_models_missing_warns(make_uow):
    """ExportModelsUseCase warns for missing models instead of failing."""
    models = [_FakeModelInfo("m1")]
    uow = make_uow(models=models, existing=["m1"])
    use_case = ExportModelsUseCase(uow)
    result = use_case.execute(names=["m1", "missing"])
    assert result.count == 1
    assert result.success is False
    assert len(result.warnings) == 1
    assert "missing" in result.warnings[0]
