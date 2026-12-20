"""Unit tests for CLI CRUD commands using a temporary SQLite database.

Tests the add, list, view, and delete commands end-to-end via
Click's CliRunner, exercising both JSON and human output formats.
"""

import json
import os
import sys
import tempfile
from pathlib import Path

import pytest
from click.testing import CliRunner

# Ensure the project root and src/ are importable so that
# ``from database import ...`` and ``from src.services import ...`` both work.
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from database.database_config import db  # noqa: E402
from database import (  # noqa: E402
    Model,
    Compartment,
    Param,
    Article,
    Situation,
    Data,
    ModelCompartment,
    ModelParam,
)
from src.cli.main import cli  # noqa: E402


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def temp_database():
    """Reconfigure the global Peewee database to a temporary SQLite file.

    Ensures each test runs against a clean, isolated database. A temporary
    file is used (rather than :memory:) because Peewee's ``db.init()`` does
    not reliably create a fresh in-memory database on re-initialization.
    """
    if not db.is_closed():
        db.close()

    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    try:
        db.init(path)
        db.connect()
        db.create_tables(
            [
                Model,
                Compartment,
                Param,
                Article,
                Situation,
                Data,
                ModelCompartment,
                ModelParam,
            ]
        )
        yield
    finally:
        if not db.is_closed():
            db.drop_tables(
                [
                    Model,
                    Compartment,
                    Param,
                    Article,
                    Situation,
                    Data,
                    ModelCompartment,
                    ModelParam,
                ]
            )
            db.close()
        try:
            os.unlink(path)
        except OSError:
            pass


@pytest.fixture
def runner():
    """Provide a Click CliRunner instance."""
    return CliRunner()


# ---------------------------------------------------------------------------
# Test data
# ---------------------------------------------------------------------------

MODEL_JSON = (
    '{"name": "test_model_01",'
    '"situation": {"name": "sit_test", "description": "Test situation"},'
    '"article": {"name": "art_test", "author": "Test Author", "date": "2024-01-01"},'
    '"compartments": [{"name": "comp_test", "expression": "dC/dt = -k*C"}],'
    '"params": [{"name": "param_test", "linear": true, "symbol": "k",'
    '"meaning": "rate constant", "min_value": 0, "max_value": 100}]}'
)

MODEL_JSON_2 = (
    '{"name": "test_model_02",'
    '"situation": {"name": "sit_test_2", "description": "Second situation"},'
    '"article": {"name": "art_test_2", "author": "Author Two", "date": "2024-02-01"},'
    '"compartments": [{"name": "comp_test_2", "expression": "dS/dt = -b*S*I"}],'
    '"params": [{"name": "param_test_2", "linear": false, "symbol": "beta",'
    '"meaning": "transmission rate"}]}'
)


def _invoke_add(runner, model_json: str, fmt: str = "json"):
    """Helper to invoke the add command.

    Global options (--format) must precede the subcommand name for Click.
    """
    return runner.invoke(
        cli, ["--format", fmt, "add", "--json", model_json]
    )


def _parse_json_output(result) -> dict:
    """Parse Click runner output as JSON."""
    return json.loads(result.output)


# ---------------------------------------------------------------------------
# add command
# ---------------------------------------------------------------------------

def test_add_json_creates_model(runner):
    """Adding a model via --json succeeds and returns JSON with created status."""
    result = _invoke_add(runner, MODEL_JSON)
    assert result.exit_code == 0, result.output
    output = _parse_json_output(result)
    assert output["meta"]["command"] == "add"
    assert output["data"]["name"] == "test_model_01"
    assert output["data"]["status"] == "created"
    assert output["errors"] is None


def test_add_duplicate_model_fails(runner):
    """Adding a model with a duplicate name fails."""
    _invoke_add(runner, MODEL_JSON)
    result = _invoke_add(runner, MODEL_JSON)
    assert result.exit_code != 0


def test_add_invalid_json_fails(runner):
    """Adding with malformed JSON fails with a validation error."""
    result = runner.invoke(
        cli, ["add", "--json", "not valid json", "--format", "json"]
    )
    assert result.exit_code != 0


def test_add_missing_name_fails(runner):
    """Adding a model without a name fails validation."""
    bad_json = '{"situation": {"name": "sit"}, "article": {"name": "art", "author": "A", "date": "2024-01-01"}, "compartments": [{"name": "c", "expression": "x"}], "params": [{"name": "p", "symbol": "s", "meaning": "m"}]}'
    result = runner.invoke(
        cli, ["add", "--json", bad_json, "--format", "json"]
    )
    assert result.exit_code != 0


def test_add_name_too_short_fails(runner):
    """Adding a model with a name shorter than 8 characters fails."""
    bad_json = '{"name": "short", "situation": {"name": "sit"}, "article": {"name": "art", "author": "A", "date": "2024-01-01"}, "compartments": [{"name": "c", "expression": "x"}], "params": [{"name": "p", "symbol": "s", "meaning": "m"}]}'
    result = runner.invoke(
        cli, ["add", "--json", bad_json, "--format", "json"]
    )
    assert result.exit_code != 0


def test_add_human_format(runner):
    """Adding a model with --format human produces human-readable output."""
    result = _invoke_add(runner, MODEL_JSON, fmt="human")
    assert result.exit_code == 0, result.output
    assert "test_model_01" in result.output
    assert "created" in result.output.lower()


# ---------------------------------------------------------------------------
# list command
# ---------------------------------------------------------------------------

def test_list_json_returns_models(runner):
    """Listing models returns JSON with the expected structure."""
    _invoke_add(runner, MODEL_JSON)
    _invoke_add(runner, MODEL_JSON_2)
    result = runner.invoke(cli, ["--format", "json", "list"])
    assert result.exit_code == 0, result.output
    output = _parse_json_output(result)
    assert output["meta"]["command"] == "list"
    assert output["meta"]["total"] == 2
    assert len(output["data"]) == 2
    names = [m["name"] for m in output["data"]]
    assert "test_model_01" in names
    assert "test_model_02" in names


def test_list_empty(runner):
    """Listing when no models exist returns an empty list."""
    result = runner.invoke(cli, ["--format", "json", "list"])
    assert result.exit_code == 0
    output = _parse_json_output(result)
    assert output["meta"]["command"] == "list"
    assert output["meta"]["total"] == 0
    assert output["data"] == []


def test_list_name_filter(runner):
    """Filtering models by name contains works."""
    _invoke_add(runner, MODEL_JSON)
    _invoke_add(runner, MODEL_JSON_2)
    result = runner.invoke(
        cli, ["--format", "json", "list", "--name-contains", "model_01"]
    )
    assert result.exit_code == 0
    output = _parse_json_output(result)
    assert len(output["data"]) == 1
    assert output["data"][0]["name"] == "test_model_01"


def test_list_human_format(runner):
    """Listing with --format human produces human-readable output."""
    _invoke_add(runner, MODEL_JSON)
    result = runner.invoke(cli, ["--format", "human", "list"])
    assert result.exit_code == 0, result.output
    assert "test_model_01" in result.output


# ---------------------------------------------------------------------------
# view command
# ---------------------------------------------------------------------------

def test_view_json_returns_model_details(runner):
    """Viewing a model returns full details as JSON."""
    _invoke_add(runner, MODEL_JSON)
    result = runner.invoke(cli, ["--format", "json", "view", "test_model_01"])
    assert result.exit_code == 0, result.output
    output = _parse_json_output(result)
    assert output["meta"]["command"] == "view"
    assert output["data"]["name"] == "test_model_01"
    assert output["data"]["article"]["name"] == "art_test"
    assert output["data"]["article"]["author"] == "Test Author"
    assert output["data"]["situation"]["name"] == "sit_test"
    assert len(output["data"]["compartments"]) == 1
    assert output["data"]["compartments"][0]["name"] == "comp_test"
    assert output["data"]["compartments"][0]["expression"] == "dC/dt = -k*C"
    assert len(output["data"]["params"]) == 1
    assert output["data"]["params"][0]["name"] == "param_test"
    assert output["data"]["params"][0]["symbol"] == "k"


def test_view_not_found(runner):
    """Viewing a non-existent model returns a not-found error."""
    result = runner.invoke(
        cli, ["--format", "json", "view", "nonexistent_model"]
    )
    assert result.exit_code != 0


# ---------------------------------------------------------------------------
# delete command
# ---------------------------------------------------------------------------

def test_delete_removes_model(runner):
    """Deleting a model removes it from the database."""
    _invoke_add(runner, MODEL_JSON)
    result = runner.invoke(
        cli, ["--format", "json", "delete", "test_model_01", "--confirm-auto"]
    )
    assert result.exit_code == 0, result.output
    output = _parse_json_output(result)
    assert output["meta"]["command"] == "delete"
    assert output["data"]["name"] == "test_model_01"
    assert output["data"]["status"] == "deleted"

    # Verify it is gone
    result = runner.invoke(cli, ["--format", "json", "list"])
    output = _parse_json_output(result)
    assert len(output["data"]) == 0


def test_delete_not_found(runner):
    """Deleting a non-existent model returns a not-found error."""
    result = runner.invoke(
        cli, ["--format", "json", "delete", "nonexistent_model", "--confirm-auto"]
    )
    assert result.exit_code != 0


def test_delete_human_format(runner):
    """Deleting with --format human produces human-readable output."""
    _invoke_add(runner, MODEL_JSON)
    result = runner.invoke(
        cli, ["--format", "human", "delete", "test_model_01", "--confirm-auto"]
    )
    assert result.exit_code == 0, result.output
    assert "test_model_01" in result.output


# ---------------------------------------------------------------------------
# Database persistence
# ---------------------------------------------------------------------------

def test_model_persisted_in_database(runner):
    """Models added via CLI are persisted and queryable via the ORM."""
    _invoke_add(runner, MODEL_JSON)
    model = Model.get_by_id("test_model_01")
    assert model is not None
    assert model.name == "test_model_01"
    assert model.article.name == "art_test"
    assert model.situation.name == "sit_test"
    assert model.data is None


def test_model_with_data_persisted(runner):
    """A model with an associated data entry persists correctly."""
    json_with_data = (
        '{"name": "test_model_data",'
        '"situation": {"name": "sit_datasrc", "description": "D"},'
        '"article": {"name": "art_datasrc", "author": "Test Author", "date": "2024-01-01"},'
        '"data": {"name": "dat_datasource", "place": "Lab", "date": "2024-01-01", "source": "url"},'
        '"compartments": [{"name": "c_datasource", "expression": "x"}],'
        '"params": [{"name": "p_datasource", "symbol": "s", "meaning": "m"}]}'
    )
    _invoke_add(runner, json_with_data)
    model = Model.get_by_id("test_model_data")
    assert model.data is not None
    assert model.data.name == "dat_datasource"
    assert model.data.place == "Lab"
