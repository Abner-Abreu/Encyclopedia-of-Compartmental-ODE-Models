"""Unit tests for src.cli.commands.delete uncovered lines.

Covers dry-run mode, confirmation prompts, service errors, and delete
returning False.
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
from src.cli.main import cli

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


MODEL_JSON = (
    '{"name": "test_model_01",'
    '"situation": {"name": "sit_test", "description": "Test situation"},'
    '"article": {"name": "art_test", "author": "Test Author", "date": "2024-01-01"},'
    '"compartments": [{"name": "comp_test", "expression": "dC/dt = -k*C"}],'
    '"params": [{"name": "param_test", "linear": true, "symbol": "k",'
    '"meaning": "rate constant", "min_value": 0, "max_value": 100}]}'
)


def _invoke(runner, args):
    return runner.invoke(cli, args)


# ---------------------------------------------------------------------------
# delete command: dry-run
# ---------------------------------------------------------------------------


def test_delete_dry_run_json(runner):
    """Dry-run with JSON format returns validated status (lines 43-47)."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])
    result = _invoke(
        runner,
        ["--format", "json", "delete", "test_model_01", "--dry-run"],
    )
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    assert output["data"]["status"] == "validated"
    assert output["data"]["dry_run"] is True


def test_delete_dry_run_human(runner):
    """Dry-run with human format prints a dry-run message (lines 48-50)."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])
    result = _invoke(
        runner,
        ["--format", "human", "delete", "test_model_01", "--dry-run"],
    )
    assert result.exit_code == 0, result.output
    assert "[DRY-RUN]" in result.output
    assert "test_model_01" in result.output


# ---------------------------------------------------------------------------
# delete command: confirmation prompt
# ---------------------------------------------------------------------------


def test_delete_confirmation_cancelled(monkeypatch, runner):
    """User cancels deletion when not confirm_auto (lines 54-56)."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])

    monkeypatch.setattr("click.confirm", lambda *a, **k: False)

    result = _invoke(
        runner,
        ["--format", "human", "delete", "test_model_01"],
    )
    assert result.exit_code == 0, result.output


# ---------------------------------------------------------------------------
# delete command: service error
# ---------------------------------------------------------------------------


def test_delete_service_error(monkeypatch, runner):
    """DeleteModelUseCase.execute raising triggers CLIError."""
    from unittest.mock import MagicMock

    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])

    mock_container = MagicMock()
    mock_container.delete_model.execute.side_effect = RuntimeError("Database error")
    monkeypatch.setattr("src.cli.main.build_container", lambda db_path=None: mock_container)

    result = _invoke(
        runner,
        ["--format", "json", "delete", "test_model_01", "--confirm-auto"],
    )
    assert result.exit_code != 0
    output = json.loads(result.output)
    assert output["errors"]["error_code"] == "CLI_ERROR"


# ---------------------------------------------------------------------------
# delete command: delete returns False
# ---------------------------------------------------------------------------


def test_delete_not_found_via_service(monkeypatch, runner):
    """DeleteModelUseCase.execute returning False raises NotFoundError."""
    from unittest.mock import MagicMock

    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])

    mock_container = MagicMock()
    mock_container.delete_model.execute.return_value = False
    monkeypatch.setattr("src.cli.main.build_container", lambda db_path=None: mock_container)

    result = _invoke(
        runner,
        ["--format", "json", "delete", "test_model_01", "--confirm-auto"],
    )
    assert result.exit_code != 0
    output = json.loads(result.output)
    assert output["errors"]["error_code"] == "NOT_FOUND"
