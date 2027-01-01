"""Unit tests for SQLite Unit of Work, tables, and base repository.

Covers missing coverage in:
- SqliteUnitOfWork (__enter__ connect path, __exit__ close path, rollback)
- Peewee table __str__ methods
- SqliteRepository base class (_to_peewee/_to_domain NotImplementedError,
  list_all, remove NotFoundError)
"""

import contextlib
import os
import sys
import tempfile
from datetime import date
from pathlib import Path

import pytest

# Ensure src/ is importable.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from domain.errors import DuplicateError, NotFoundError
from domain.model_filters import ModelFilters
from infrastructure.database.config import create_database
from infrastructure.database.repositories.base import SqliteRepository
from infrastructure.database.repositories.model_repository import (
    SqliteModelRepository,
)
from infrastructure.database.tables import (
    Article,
    Compartment,
    Data,
    Model,
    ModelCompartment,
    ModelParam,
    Param,
    Situation,
    database_proxy,
)
from infrastructure.database.unit_of_work import SqliteUnitOfWork

TABLES = [
    Model,
    Compartment,
    Param,
    Article,
    Situation,
    Data,
    ModelCompartment,
    ModelParam,
]


@pytest.fixture
def database():
    """Temporary SQLite database with all tables created."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    test_db = create_database(path)
    database_proxy.initialize(test_db)

    test_db.connect()
    test_db.create_tables(TABLES)
    try:
        yield test_db
    finally:
        test_db.drop_tables(TABLES)
        test_db.close()
        with contextlib.suppress(OSError):
            os.unlink(path)


# ---------------------------------------------------------------------------
# SqliteUnitOfWork tests
# ---------------------------------------------------------------------------


class TestSqliteUnitOfWork:
    """Tests for SqliteUnitOfWork covering connection lifecycle."""

    def test_enter_connects_when_closed(self, database):
        """__enter__ connects when the database was closed."""
        # Close the connection first
        database.close()
        assert database.is_closed()

        uow = SqliteUnitOfWork(database)
        with uow as uow_instance:
            assert uow_instance is uow
            # After entering, connection should be open
            assert not database.is_closed()

        # After exiting, connection should be closed (it was opened by us)
        assert database.is_closed()

    def test_enter_reuses_open_connection(self, database):
        """__enter__ does not close an already-open connection."""
        assert not database.is_closed()

        uow = SqliteUnitOfWork(database)
        with uow:
            pass

        # Connection should still be open (we didn't open it)
        assert not database.is_closed()

    def test_rollback_raises(self, database):
        """rollback() raises RuntimeError."""
        uow = SqliteUnitOfWork(database)
        with pytest.raises(RuntimeError, match="Unit of Work rollback requested"):
            uow.rollback()


class TestTablesStr:
    """Tests for Peewee table __str__ methods."""

    def test_article_str(self, database):
        article = Article(name="art_1", author="Author", date=date(2024, 1, 1))
        assert str(article) == "art_1"

    def test_compartment_str(self, database):
        compartment = Compartment(name="comp_1")
        assert str(compartment) == "comp_1"

    def test_data_str(self, database):
        data = Data(name="dat_1", place="Lab", date=date(2024, 1, 1), source="url")
        assert str(data) == "dat_1"

    def test_param_str(self, database):
        param = Param(name="param_1")
        assert str(param) == "param_1"

    def test_situation_str(self, database):
        situation = Situation(name="sit_1", description="desc")
        assert str(situation) == "sit_1"

    def test_model_str(self, database):
        model = Model(name="model_1", article="art_1", situation="sit_1", data=None)
        assert str(model) == "model_1"


# ---------------------------------------------------------------------------
# SqliteRepository base class tests
# ---------------------------------------------------------------------------


class TestSqliteRepositoryBase:
    """Tests for SqliteRepository base class methods that were uncovered."""

    @pytest.fixture
    def repo(self, database):
        """Create a SqliteModelRepository instance."""
        return SqliteModelRepository()

    def test_list_all(self, database, repo):
        """list_all() returns all entities."""
        Article.create(name="art_1", author="Author", date=date(2024, 1, 1))
        Situation.create(name="sit_1", description="desc")
        Model.create(name="m1", article="art_1", situation="sit_1", data=None)
        Model.create(name="m2", article="art_1", situation="sit_1", data=None)

        results = repo.list_all()
        names = {r.name for r in results}
        assert "m1" in names
        assert "m2" in names

    def test_remove_not_found(self, database, repo):
        """remove() raises NotFoundError when entity doesn't exist."""
        with pytest.raises(NotFoundError, match="not found"):
            repo.remove("nonexistent_model")

    def test_to_peewee_not_implemented(self):
        """_to_peewee raises NotImplementedError on base class."""
        repo = SqliteRepository(Article)
        with pytest.raises(NotImplementedError, match=r"^$"):
            repo._to_peewee(Article(name="x", author="A", date=date(2024, 1, 1)))

    def test_to_domain_not_implemented(self):
        """_to_domain raises NotImplementedError on base class."""
        repo = SqliteRepository(Article)
        # Create a mock peewee model instance
        peewee = Article(name="x", author="A", date=date(2024, 1, 1))
        with pytest.raises(NotImplementedError, match=r"^$"):
            repo._to_domain(peewee)


# ---------------------------------------------------------------------------
# SqliteModelRepository tests (base repository methods)
# ---------------------------------------------------------------------------


class TestSqliteModelRepository:
    """Tests for SqliteModelRepository covering base repository methods
    and model-specific queries."""

    @pytest.fixture
    def repo(self, database):
        return SqliteModelRepository()

    @pytest.fixture
    def setup_data(self, database):
        """Create prerequisite article, situation, and model rows."""
        Article.create(name="art_1", author="Author", date=date(2024, 1, 1))
        Situation.create(name="sit_1", description="desc")
        Model.create(name="model_1", article="art_1", situation="sit_1", data=None)
        Model.create(name="model_2", article="art_1", situation="sit_1", data=None)

    def test_add(self, database, repo, setup_data):
        """add() inserts a new model entity."""
        from domain.models.model import Model as DomainModel

        new_model = DomainModel(name="model_3", article="art_1", situation="sit_1", data=None)
        result = repo.add(new_model)
        assert result.name == "model_3"
        # Verify it was actually persisted
        fetched = repo.get("model_3")
        assert fetched.name == "model_3"

    def test_add_duplicate_raises(self, database, repo, setup_data):
        """add() raises DuplicateError when entity already exists."""
        from domain.models.model import Model as DomainModel

        dup_model = DomainModel(name="model_1", article="art_1", situation="sit_1", data=None)
        with pytest.raises(DuplicateError, match="already exists"):
            repo.add(dup_model)

    def test_get(self, database, repo, setup_data):
        """get() returns an existing entity."""
        result = repo.get("model_1")
        assert result.name == "model_1"
        assert result.article.name == "art_1"
        assert result.situation.name == "sit_1"

    def test_get_not_found(self, database, repo, setup_data):
        """get() raises NotFoundError for non-existent entity."""
        with pytest.raises(NotFoundError, match="not found"):
            repo.get("nonexistent_model")

    def test_get_or_create_existing(self, database, repo, setup_data):
        """get_or_create() returns existing entity."""
        from domain.models.model import Model as DomainModel

        existing = DomainModel(name="model_1", article="art_1", situation="sit_1", data=None)
        result = repo.get_or_create(existing)
        assert result.name == "model_1"

    def test_get_or_create_new(self, database, repo, setup_data):
        """get_or_create() creates new entity when not found."""
        from domain.models.model import Model as DomainModel

        new_model = DomainModel(name="model_3", article="art_1", situation="sit_1", data=None)
        result = repo.get_or_create(new_model)
        assert result.name == "model_3"
        # Verify it was persisted
        fetched = repo.get("model_3")
        assert fetched.name == "model_3"

    def test_find_filtered_none(self, database, repo, setup_data):
        """find_filtered(None) returns all models ordered by name."""
        results = repo.find_filtered(None)
        names = {r.name for r in results}
        assert "model_1" in names
        assert "model_2" in names

    def test_find_filtered_name_contains(self, database, repo, setup_data):
        """find_filtered() with name_contains filters results."""
        results = repo.find_filtered(
            type(
                "Filters",
                (),
                {
                    "name_contains": "model_1",
                    "parameter_contains": None,
                    "compartment_contains": None,
                    "situation_contains": None,
                    "article_contains": None,
                    "all_linear": False,
                },
            )
        )
        assert len(results) == 1
        assert results[0].name == "model_1"

    def test_find_filtered_all_linear(self, database, repo, setup_data):
        """find_filtered() with all_linear=True filters to linear-only models."""
        # Add a param with linear=False to model_2
        Param.create(name="param_1")
        from infrastructure.database.tables import ModelParam as PeeweeModelParam

        PeeweeModelParam.create(
            model="model_2", param="param_1", linear=False, meaning="m", symbol="k"
        )

        filters = ModelFilters(
            name_contains=None,
            parameter_contains=None,
            compartment_contains=None,
            situation_contains=None,
            article_contains=None,
            all_linear=True,
        )
        results = repo.find_filtered(filters)
        # model_2 has a non-linear param, so it should be excluded
        names = {r.name for r in results}
        assert "model_1" in names
        assert "model_2" not in names

    def test_get_full(self, database, repo, setup_data):
        """get_full() returns the complete model aggregate."""
        from domain.models.model_info import ModelInfo as DomainModelInfo

        result = repo.get_full("model_1")
        assert isinstance(result, DomainModelInfo)
        assert result.name == "model_1"
        assert result.article.name == "art_1"
        assert result.situation.name == "sit_1"

    def test_get_full_not_found(self, database, repo, setup_data):
        """get_full() raises NotFoundError for non-existent model."""
        with pytest.raises(NotFoundError, match="not found"):
            repo.get_full("nonexistent_model")
