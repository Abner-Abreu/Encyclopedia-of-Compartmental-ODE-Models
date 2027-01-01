"""Unit tests for SQLite repository implementations.

Covers missing coverage in:
- SqliteModelCompartmentRepository (get, remove, exists, get_by_model,
  add_relationship, remove_relationship)
- SqliteModelParamRepository (get, remove, exists, get_by_model,
  add_relationship, remove_relationship)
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
from domain.models.model_compartment import ModelCompartment as DomainModelCompartment
from domain.models.model_param import ModelParam as DomainModelParam
from infrastructure.database.config import create_database
from infrastructure.database.repositories.model_compartment_repository import (
    SqliteModelCompartmentRepository,
)
from infrastructure.database.repositories.model_param_repository import (
    SqliteModelParamRepository,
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
# SqliteModelCompartmentRepository tests
# ---------------------------------------------------------------------------


class TestSqliteModelCompartmentRepository:
    """Tests for SqliteModelCompartmentRepository."""

    @pytest.fixture
    def repo(self, database):
        return SqliteModelCompartmentRepository()

    @pytest.fixture
    def setup_data(self, database):
        """Create prerequisite rows."""
        Article.create(name="art_1", author="Author", date=date(2024, 1, 1))
        Situation.create(name="sit_1", description="desc")
        Model.create(name="model_1", article="art_1", situation="sit_1", data=None)
        Compartment.create(name="comp_1")

    def test_add_relationship_success(self, database, repo, setup_data):
        """Creating a model-compartment relationship succeeds."""
        result = repo.add_relationship("model_1", "comp_1", "dx/dt = -k*x")
        assert isinstance(result, DomainModelCompartment)
        assert result.model.name == "model_1"
        assert result.compartment.name == "comp_1"
        assert result.expression == "dx/dt = -k*x"

    def test_add_relationship_duplicate_raises(self, database, repo, setup_data):
        """Adding an existing relationship raises DuplicateError."""
        repo.add_relationship("model_1", "comp_1", "dx/dt = -k*x")
        with pytest.raises(DuplicateError, match="already exists"):
            repo.add_relationship("model_1", "comp_1", "dx/dt = -k*x")

    def test_get_by_model(self, database, repo, setup_data):
        """Retrieving relationships by model name returns matching rows."""
        repo.add_relationship("model_1", "comp_1", "dx/dt = -k*x")
        Compartment.create(name="comp_2")
        repo.add_relationship("model_1", "comp_2", "dy/dt = -k*y")

        results = repo.get_by_model("model_1")
        assert len(results) == 2
        assert all(r.model.name == "model_1" for r in results)

    def test_get_by_model_empty(self, database, repo, setup_data):
        """Retrieving relationships for a model with none returns empty."""
        results = repo.get_by_model("nonexistent_model")
        assert results == []

    def test_get_success(self, database, repo, setup_data):
        """Getting a relationship by model name returns it."""
        repo.add_relationship("model_1", "comp_1", "dx/dt = -k*x")
        result = repo.get("model_1")
        assert result.model.name == "model_1"
        assert result.compartment.name == "comp_1"

    def test_get_not_found(self, database, repo, setup_data):
        """Getting a non-existent relationship raises NotFoundError."""
        with pytest.raises(NotFoundError, match="not found"):
            repo.get("nonexistent_model")

    def test_remove_all_for_model(self, database, repo, setup_data):
        """Removing all relationships for a model works."""
        repo.add_relationship("model_1", "comp_1", "dx/dt = -k*x")
        repo.remove("model_1")
        assert repo.exists("model_1") is False

    def test_exists_true(self, database, repo, setup_data):
        """exists() returns True when relationships exist."""
        repo.add_relationship("model_1", "comp_1", "dx/dt = -k*x")
        assert repo.exists("model_1") is True

    def test_exists_false(self, database, repo, setup_data):
        """exists() returns False when no relationships exist."""
        assert repo.exists("nonexistent_model") is False

    def test_remove_relationship_success(self, database, repo, setup_data):
        """Removing a single relationship works."""
        repo.add_relationship("model_1", "comp_1", "dx/dt = -k*x")
        repo.remove_relationship("model_1", "comp_1")
        assert repo.exists("model_1") is False


# ---------------------------------------------------------------------------
# SqliteModelParamRepository tests
# ---------------------------------------------------------------------------


class TestSqliteModelParamRepository:
    """Tests for SqliteModelParamRepository."""

    @pytest.fixture
    def repo(self, database):
        return SqliteModelParamRepository()

    @pytest.fixture
    def setup_data(self, database):
        """Create prerequisite rows."""
        Article.create(name="art_1", author="Author", date=date(2024, 1, 1))
        Situation.create(name="sit_1", description="desc")
        Model.create(name="model_1", article="art_1", situation="sit_1", data=None)
        Param.create(name="param_1")

    def test_add_relationship_success(self, database, repo, setup_data):
        """Creating a model-param relationship succeeds."""
        result = repo.add_relationship("model_1", "param_1", True, "rate", "k", 0.0, 1.0)
        assert isinstance(result, DomainModelParam)
        assert result.model.name == "model_1"
        assert result.param.name == "param_1"
        assert result.linear is True

    def test_add_relationship_duplicate_raises(self, database, repo, setup_data):
        """Adding an existing relationship raises DuplicateError."""
        repo.add_relationship("model_1", "param_1", True, "rate", "k", 0.0, 1.0)
        with pytest.raises(DuplicateError, match="already exists"):
            repo.add_relationship("model_1", "param_1", True, "rate", "k", 0.0, 1.0)

    def test_get_by_model(self, database, repo, setup_data):
        """Retrieving parameter relationships by model name returns matching rows."""
        repo.add_relationship("model_1", "param_1", True, "rate", "k", 0.0, 1.0)
        Param.create(name="param_2")
        repo.add_relationship("model_1", "param_2", False, "gain", "g", 0.0, 10.0)

        results = repo.get_by_model("model_1")
        assert len(results) == 2
        assert all(r.model.name == "model_1" for r in results)

    def test_get_by_model_empty(self, database, repo, setup_data):
        """Retrieving parameter relationships for a model with none returns empty."""
        results = repo.get_by_model("nonexistent_model")
        assert results == []

    def test_get_success(self, database, repo, setup_data):
        """Getting a relationship by model name returns it."""
        repo.add_relationship("model_1", "param_1", True, "rate", "k", 0.0, 1.0)
        result = repo.get("model_1")
        assert result.model.name == "model_1"
        assert result.param.name == "param_1"

    def test_get_not_found(self, database, repo, setup_data):
        """Getting a non-existent relationship raises NotFoundError."""
        with pytest.raises(NotFoundError, match="not found"):
            repo.get("nonexistent_model")

    def test_remove_all_for_model(self, database, repo, setup_data):
        """Removing all relationships for a model works."""
        repo.add_relationship("model_1", "param_1", True, "rate", "k", 0.0, 1.0)
        repo.remove("model_1")
        assert repo.exists("model_1") is False

    def test_exists_true(self, database, repo, setup_data):
        """exists() returns True when relationships exist."""
        repo.add_relationship("model_1", "param_1", True, "rate", "k", 0.0, 1.0)
        assert repo.exists("model_1") is True

    def test_exists_false(self, database, repo, setup_data):
        """exists() returns False when no relationships exist."""
        assert repo.exists("nonexistent_model") is False

    def test_remove_relationship_success(self, database, repo, setup_data):
        """Removing a single relationship works."""
        repo.add_relationship("model_1", "param_1", True, "rate", "k", 0.0, 1.0)
        repo.remove_relationship("model_1", "param_1")
        assert repo.exists("model_1") is False
