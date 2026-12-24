"""Unit tests for src.cli.commands.list uncovered lines.

Covers the exception handling path when service.to_list raises.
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

from database import (
    Article,
    Compartment,
    Data,
    Model,
    ModelCompartment,
    ModelParam,
    Param,
    Situation,
)
from database.database_config import db
from src.cli.main import cli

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
# list command: service error
# ---------------------------------------------------------------------------


def test_list_service_error(monkeypatch, runner):
    """ListModelsUseCase.execute raising triggers CLIError."""
    from unittest.mock import MagicMock

    mock_container = MagicMock()
    mock_container.list_models.execute.side_effect = RuntimeError("Database connection failed")
    monkeypatch.setattr("src.cli.main.build_container", lambda db_path=None: mock_container)

    result = _invoke(runner, ["--format", "json", "list"])
    assert result.exit_code != 0
    output = json.loads(result.output)
    assert output["errors"]["error_code"] == "CLI_ERROR"
