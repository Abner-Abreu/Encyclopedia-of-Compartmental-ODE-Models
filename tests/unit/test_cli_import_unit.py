"""Unit tests for src.cli.commands.import_ (lines 22-97).

Covers import command including dry-run validation, invalid files,
and human format output.
"""

import contextlib
import json
import os
import sys
import tempfile
from pathlib import Path

import pytest
from click.testing import CliRunner

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from cli.main import cli
from infrastructure.database.config import create_database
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

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(autouse=True)
def temp_database():
    """Reconfigure the Peewee database proxy to a temporary SQLite file."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    test_db = create_database(path)
    database_proxy.initialize(test_db)

    try:
        test_db.connect()
        test_db.create_tables(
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
        test_db.drop_tables(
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
        test_db.close()
        with contextlib.suppress(OSError):
            os.unlink(path)


@pytest.fixture
def runner():
    """Provide a Click CliRunner instance."""
    return CliRunner()


IMPORT_DATA_VALID = {
    "models": [
        {
            "name": "imported_model_01",
            "situation": {"name": "sit_import_1", "description": "Sit 1"},
            "article": {
                "name": "art_import_1",
                "author": "Author One",
                "date": "2024-01-01",
            },
            "compartments": [{"name": "comp_import_1", "expression": "dC/dt = -k*C"}],
            "params": [
                {
                    "name": "param_import_1",
                    "linear": True,
                    "symbol": "k",
                    "meaning": "rate",
                    "min_value": 0,
                    "max_value": 100,
                }
            ],
        }
    ]
}

IMPORT_DATA_MISSING_MODELS = {"other_key": []}


def _write_temp_file(content: str, suffix: str = ".json") -> str:
    fd, path = tempfile.mkstemp(suffix=suffix)
    with os.fdopen(fd, "w") as f:
        f.write(content)
    return path


def _invoke(runner, args):
    return runner.invoke(cli, args)


# ---------------------------------------------------------------------------
# import command: valid import
# ---------------------------------------------------------------------------


def test_import_json_valid(runner):
    """Importing a valid JSON file imports models (lines 77-95)."""
    path = _write_temp_file(json.dumps(IMPORT_DATA_VALID))
    try:
        result = _invoke(
            runner,
            ["--format", "json", "import", path],
        )
        assert result.exit_code == 0, result.output
        output = json.loads(result.output)
        assert output["data"]["status"] == "imported"
    finally:
        os.unlink(path)


def test_import_human_format(runner):
    """Import with human format renders human output (line 97)."""
    path = _write_temp_file(json.dumps(IMPORT_DATA_VALID))
    try:
        result = _invoke(
            runner,
            ["--format", "human", "import", path],
        )
        assert result.exit_code == 0, result.output
        assert "Import status:" in result.output
        assert "Inserted: 1" in result.output
    finally:
        os.unlink(path)


# ---------------------------------------------------------------------------
# import command: dry-run
# ---------------------------------------------------------------------------


def test_import_dry_run_json(runner):
    """Dry-run import validates without persisting (lines 41-75)."""
    path = _write_temp_file(json.dumps(IMPORT_DATA_VALID))
    try:
        result = _invoke(
            runner,
            ["--format", "json", "import", path, "--dry-run"],
        )
        assert result.exit_code == 0, result.output
        output = json.loads(result.output)
        assert output["data"]["status"] == "validated"
        assert output["data"]["dry_run"] is True
    finally:
        os.unlink(path)


def test_import_dry_run_human(runner):
    """Dry-run import with human format prints validated message (line 74)."""
    path = _write_temp_file(json.dumps(IMPORT_DATA_VALID))
    try:
        result = _invoke(
            runner,
            ["--format", "human", "import", path, "--dry-run"],
        )
        assert result.exit_code == 0, result.output
        assert "[DRY-RUN]" in result.output
    finally:
        os.unlink(path)


# ---------------------------------------------------------------------------
# import command: dry-run validation failures
# ---------------------------------------------------------------------------


def test_import_dry_run_missing_models_key(runner):
    """Dry-run without 'models' key raises ImportError (lines 45-49)."""
    path = _write_temp_file(json.dumps(IMPORT_DATA_MISSING_MODELS))
    try:
        result = _invoke(
            runner,
            ["--format", "json", "import", path, "--dry-run"],
        )
        assert result.exit_code != 0
        output = json.loads(result.output)
        assert output["errors"]["error_code"] == "IMPORT_ERROR"
    finally:
        os.unlink(path)


def test_import_dry_run_model_not_dict(runner):
    """Dry-run with non-dict model entry raises ImportError (lines 50-55)."""
    data = {"models": ["not a dict"]}
    path = _write_temp_file(json.dumps(data))
    try:
        result = _invoke(
            runner,
            ["--format", "json", "import", path, "--dry-run"],
        )
        assert result.exit_code != 0
        output = json.loads(result.output)
        assert output["errors"]["error_code"] == "IMPORT_ERROR"
    finally:
        os.unlink(path)


def test_import_dry_run_model_missing_name(runner):
    """Dry-run with model missing name raises ImportError (lines 56-60)."""
    data = {"models": [{"compartments": [], "params": []}]}
    path = _write_temp_file(json.dumps(data))
    try:
        result = _invoke(
            runner,
            ["--format", "json", "import", path, "--dry-run"],
        )
        assert result.exit_code != 0
        output = json.loads(result.output)
        assert output["errors"]["error_code"] == "IMPORT_ERROR"
    finally:
        os.unlink(path)


# ---------------------------------------------------------------------------
# import command: invalid file
# ---------------------------------------------------------------------------


def test_import_invalid_json_file(runner):
    """Importing an invalid JSON file raises ImportError (lines 29-36)."""
    path = _write_temp_file("not valid json {{{")
    try:
        result = _invoke(
            runner,
            ["--format", "json", "import", path],
        )
        assert result.exit_code != 0
        output = json.loads(result.output)
        assert output["errors"]["error_code"] == "IMPORT_ERROR"
    finally:
        os.unlink(path)


def test_import_nonexistent_file(runner):
    """Importing a nonexistent file raises ImportError (lines 29-36)."""
    result = _invoke(
        runner,
        ["--format", "json", "import", "/nonexistent/path/file.json"],
    )
    assert result.exit_code != 0
