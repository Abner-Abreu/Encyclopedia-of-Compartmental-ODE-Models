"""Unit tests for src.cli.commands.search (lines 58-91).

Covers the full search command body including all filter options
and both JSON and human output formats.
"""

import json
import os
import sys
import tempfile
from pathlib import Path

import pytest
from click.testing import CliRunner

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
    """Reconfigure the global Peewee database to a temporary SQLite file."""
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


def _invoke(runner, args):
    return runner.invoke(cli, args)


# ---------------------------------------------------------------------------
# search command: no filters (JSON)
# ---------------------------------------------------------------------------

def test_search_no_filters_json(runner):
    """Search with no filters returns all models as JSON (lines 58-89)."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON_2])

    result = _invoke(runner, ["--format", "json", "search"])
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    assert output["meta"]["command"] == "search"
    assert output["meta"]["total"] == 2
    assert len(output["data"]) == 2


# ---------------------------------------------------------------------------
# search command: with filters (JSON)
# ---------------------------------------------------------------------------

def test_search_name_filter_json(runner):
    """Search with --name-contains filters results (lines 58-89)."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON_2])

    result = _invoke(
        runner,
        [
            "--format", "json", "search",
            "--name-contains", "model_01",
        ],
    )
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    assert len(output["data"]) == 1
    assert output["data"][0]["name"] == "test_model_01"


def test_search_all_linear_json(runner):
    """Search with --all-linear filters to linear-only models (lines 58-89)."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON_2])

    result = _invoke(
        runner,
        ["--format", "json", "search", "--all-linear"],
    )
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    names = [m["name"] for m in output["data"]]
    assert "test_model_01" in names
    assert "test_model_02" not in names


# ---------------------------------------------------------------------------
# search command: human format
# ---------------------------------------------------------------------------

def test_search_human_format(runner):
    """Search with human format renders human output (lines 90-91)."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])

    result = _invoke(
        runner, ["--format", "human", "search"]
    )
    assert result.exit_code == 0, result.output
    assert "test_model_01" in result.output
