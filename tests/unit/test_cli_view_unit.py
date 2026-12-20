"""Unit tests for src.cli.commands.view uncovered lines.

Covers human format output and the CLIError exception path.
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


def _invoke(runner, args):
    return runner.invoke(cli, args)


# ---------------------------------------------------------------------------
# view command: human format
# ---------------------------------------------------------------------------

def test_view_human_format(runner):
    """View with human format renders human output (line 37)."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])

    result = _invoke(
        runner, ["--format", "human", "view", "test_model_01"]
    )
    assert result.exit_code == 0, result.output
    assert "test_model_01" in result.output


# ---------------------------------------------------------------------------
# view command: service error (non-ValueError)
# ---------------------------------------------------------------------------

def test_view_service_error(monkeypatch, runner):
    """service.get_all raising a non-ValueError triggers CLIError (lines 28-29)."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])

    def mock_get_all(self, name):
        raise RuntimeError("Database error")

    monkeypatch.setattr(
        "src.services.service_handler.ServiceHandler.get_all",
        mock_get_all,
    )

    result = _invoke(
        runner, ["--format", "json", "view", "test_model_01"]
    )
    assert result.exit_code != 0
    output = json.loads(result.output)
    assert output["errors"]["error_code"] == "CLI_ERROR"
