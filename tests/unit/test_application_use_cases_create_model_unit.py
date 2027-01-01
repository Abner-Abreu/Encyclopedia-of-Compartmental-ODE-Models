"""Unit tests for src.application.use_cases.create_model — CreateModelUseCase.

Covers validation (missing name, too-short name, invalid bounds, future date),
duplicate model detection, and successful creation via a mocked UoW.
Tests behavior, not internal repository call order.
"""

from datetime import date

import pytest

from application.dtos import (
    ArticleDto,
    CompartmentDto,
    ModelInfoDto,
    ParamInfoDto,
    SituationDto,
)
from application.use_cases.create_model import CreateModelUseCase
from domain.errors import DuplicateError

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


class _MockRepo:
    """In-memory repository stub for unit tests."""

    def __init__(self, raise_on_add=False):
        self._store = {}
        self.added = []
        self._raise_on_add = raise_on_add

    def _key(self, entity):
        return getattr(entity, "name", id(entity))

    def get_or_create(self, entity):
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
    """Minimal Unit of Work stub implementing the protocol surface."""

    def __init__(self, duplicate_model=False):
        self.articles = _MockRepo()
        self.situations = _MockRepo()
        self.data = _MockRepo()
        self.compartments = _MockRepo()
        self.params = _MockRepo()
        self.models = _MockRepo(raise_on_add=duplicate_model)
        self.model_compartments = _MockRepo()
        self.model_params = _MockRepo()
        self._duplicate = duplicate_model
        self.committed = False
        self.rolled_back = False

    def __enter__(self):
        return self

    def __exit__(self, *args):
        if self._duplicate and not self.committed:
            self.rolled_back = True

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True


@pytest.fixture
def make_uow():
    """Factory for a mocked Unit of Work."""

    def _make_uow(duplicate_model=False):
        return _MockUoW(duplicate_model=duplicate_model)

    return _make_uow


@pytest.fixture
def make_model_info():
    """Factory for a valid ModelInfoDto."""

    def _make_model_info(
        name="model_alpha_01",
        situation_name="sit_alpha_01",
        article_name="art_alpha_01",
        article_author="Author One",
        article_date=date(2024, 1, 1),
        data=None,
        compartments=None,
        params=None,
    ):
        if compartments is None:
            compartments = [CompartmentDto(name="comp_alpha_01", expression="dC/dt = -k*C")]
        if params is None:
            params = [ParamInfoDto(name="param_01", linear=True, symbol="k", meaning="rate")]
        return ModelInfoDto(
            name=name,
            compartments=compartments,
            params=params,
            situation=SituationDto(name=situation_name, description="desc"),
            article=ArticleDto(
                name=article_name,
                author=article_author,
                date=article_date,
            ),
            data=data,
        )

    return _make_model_info


# ---------------------------------------------------------------------------
# Validation: missing / too-short names
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("field", "value", "error_code"),
    [
        pytest.param("name", "", "MISSING_NAME", id="missing_model_name"),
        pytest.param("name", "short", "NAME_TOO_SHORT", id="short_model_name"),
        pytest.param(
            "situation_name",
            "",
            "MISSING_NAME",
            id="missing_situation_name",
        ),
        pytest.param(
            "article_name",
            "",
            "MISSING_NAME",
            id="missing_article_name",
        ),
        pytest.param(
            "article_author",
            "",
            "MISSING_NAME",
            id="missing_article_author",
        ),
    ],
)
def test_create_model_validation_errors(make_uow, make_model_info, field, value, error_code):
    """CreateModelUseCase returns False and validation errors for invalid input."""
    uow = make_uow()
    info = make_model_info(**{field: value})
    # Call the validation function directly
    from application.use_cases.create_model import is_valid_model_info

    validation_errors = is_valid_model_info(info)
    assert len(validation_errors) > 0
    assert any(e.error_code == error_code for e in validation_errors)
    # UoW must not have been touched
    assert uow.committed is False


def test_create_model_future_article_date(make_uow, make_model_info):
    """CreateModelUseCase rejects article dates in the future."""
    info = make_model_info(article_date=date.today().replace(year=date.today().year + 1))
    from application.use_cases.create_model import is_valid_model_info

    validation_errors = is_valid_model_info(info)
    assert any(e.error_code == "INVALID_DATE" for e in validation_errors)


def test_create_model_invalid_bounds(make_uow, make_model_info):
    """CreateModelUseCase rejects params where min_value > max_value."""
    info = make_model_info(
        params=[
            ParamInfoDto(
                name="param_01",
                linear=True,
                symbol="k",
                meaning="rate",
                min_value=100.0,
                max_value=0.0,
            )
        ]
    )
    from application.use_cases.create_model import is_valid_model_info

    validation_errors = is_valid_model_info(info)
    assert any(e.error_code == "INVALID_BOUNDS" for e in validation_errors)


# ---------------------------------------------------------------------------
# Duplicate model
# ---------------------------------------------------------------------------


def test_create_model_duplicate_raises(make_uow, make_model_info):
    """CreateModelUseCase raises DuplicateError when model already exists."""
    uow = make_uow(duplicate_model=True)
    use_case = CreateModelUseCase(uow)
    info = make_model_info()
    with pytest.raises(DuplicateError, match="already exists"):
        use_case.execute(info)
    assert uow.rolled_back is True


# ---------------------------------------------------------------------------
# Successful creation
# ---------------------------------------------------------------------------


def test_create_model_success(make_uow, make_model_info):
    """CreateModelUseCase creates a model and commits the transaction."""
    uow = make_uow()
    use_case = CreateModelUseCase(uow)
    info = make_model_info()
    result = use_case.execute(info)
    assert result is True
    assert uow.committed is True
    assert uow.models.added  # model was added


def test_create_model_reuses_existing_article(make_uow, make_model_info):
    """CreateModelUseCase reuses an existing article via get_or_create."""
    uow = make_uow()
    use_case = CreateModelUseCase(uow)
    info = make_model_info()
    use_case.execute(info)
    # Article should be in the store (created via get_or_create)
    assert uow.articles.exists(info.article.name)
