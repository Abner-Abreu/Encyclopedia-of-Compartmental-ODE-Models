"""Unit tests for src.cli.commands.add uncovered lines.

Covers dry-run mode, invalid JSON, date parsing errors, name validation,
interactive mode, and service error handling.
"""

import json
import os
import sys
import tempfile
from datetime import date
from pathlib import Path
from unittest.mock import MagicMock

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
from src.cli.commands.add import _parse_date
from src.cli.errors import ValidationError, ServiceError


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
# _parse_date
# ---------------------------------------------------------------------------

def test_parse_date_valid():
    """_parse_date converts a valid ISO date string to a date object."""
    result = _parse_date("2024-01-01")
    assert result == date(2024, 1, 1)


def test_parse_date_invalid_raises():
    """_parse_date raises ValidationError for an invalid date string."""
    with pytest.raises(ValidationError):
        _parse_date("not-a-date")


def test_parse_date_none_raises():
    """_parse_date raises ValidationError for None input."""
    with pytest.raises(ValidationError):
        _parse_date(None)


# ---------------------------------------------------------------------------
# add command: invalid JSON
# ---------------------------------------------------------------------------

def test_add_invalid_json_error_code(runner):
    """Invalid JSON input raises ValidationError (covered lines 80-81)."""
    result = _invoke(
        runner, ["--format", "json", "add", "--json", "not valid json"]
    )
    assert result.exit_code != 0
    output = json.loads(result.output)
    assert output["errors"]["error_code"] == "VALIDATION_ERROR"


# ---------------------------------------------------------------------------
# add command: dry-run
# ---------------------------------------------------------------------------

def test_add_dry_run_json(runner):
    """Dry-run with JSON format validates without persisting (lines 94-100)."""
    result = _invoke(
        runner, ["--format", "json", "add", "--json", MODEL_JSON, "--dry-run"]
    )
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    assert output["data"]["status"] == "validated"
    assert output["data"]["dry_run"] is True


def test_add_dry_run_human(runner):
    """Dry-run with human format prints a dry-run message (lines 101-104)."""
    result = _invoke(
        runner, ["--format", "human", "add", "--json", MODEL_JSON, "--dry-run"]
    )
    assert result.exit_code == 0, result.output
    assert "[DRY-RUN]" in result.output
    assert "test_model_01" in result.output


# ---------------------------------------------------------------------------
# add command: name validation
# ---------------------------------------------------------------------------

def test_add_missing_name(runner):
    """Missing model name raises ValidationError (line 143)."""
    bad_json = '{"situation": {"name": "sit"}, "article": {"name": "art", "author": "A", "date": "2024-01-01"}, "compartments": [{"name": "c", "expression": "x"}], "params": [{"name": "p", "symbol": "s", "meaning": "m"}]}'
    result = _invoke(
        runner, ["--format", "json", "add", "--json", bad_json]
    )
    assert result.exit_code != 0
    output = json.loads(result.output)
    assert output["errors"]["error_code"] == "VALIDATION_ERROR"


def test_add_name_too_short(runner):
    """Name shorter than 8 chars raises ValidationError (line 146)."""
    bad_json = '{"name": "short", "situation": {"name": "sit"}, "article": {"name": "art", "author": "A", "date": "2024-01-01"}, "compartments": [{"name": "c", "expression": "x"}], "params": [{"name": "p", "symbol": "s", "meaning": "m"}]}'
    result = _invoke(
        runner, ["--format", "json", "add", "--json", bad_json]
    )
    assert result.exit_code != 0
    output = json.loads(result.output)
    assert output["errors"]["error_code"] == "VALIDATION_ERROR"


# ---------------------------------------------------------------------------
# add command: service error
# ---------------------------------------------------------------------------

def test_add_service_error(monkeypatch, runner):
    """A service exception raises ServiceError (lines 108-109)."""

    def mock_create_complete(self, model_info):
        raise RuntimeError("Database connection failed")

    monkeypatch.setattr(
        "src.cli.commands.add.ServiceHandler.create_complete",
        mock_create_complete,
    )

    result = _invoke(
        runner, ["--format", "json", "add", "--json", MODEL_JSON]
    )
    assert result.exit_code != 0
    output = json.loads(result.output)
    assert output["errors"]["error_code"] == "SERVICE_ERROR"


# ---------------------------------------------------------------------------
# add command: interactive mode
# ---------------------------------------------------------------------------

def test_add_interactive_mode(monkeypatch, runner):
    """Interactive add mode echoes the prompt (lines 89-91)."""

    monkeypatch.setattr("click.echo", lambda *a, **k: None)

    # Provide interactive inputs via click.prompt mock
    inputs = iter([
        "interactive_model_01",  # name (str, 8+ chars)
        "sit_interactive",       # situation name (str, 8+ chars)
        "A situation description",  # situation description (str)
        "art_interactive_01",    # article title (str, 8+ chars)
        "Author One",            # article author (str, 8+ chars)
        "2024-01-01",            # article date (str)
        1,                       # number of compartments (int)
        "comp_interactive",      # compartment name (str, 8+ chars)
        "dC/dt = -k*C",          # compartment expression (str)
        1,                       # number of parameters (int)
        "param_interactive",     # param name (str, 8+ chars)
        "k",                     # param symbol (str)
        "rate constant value",   # param meaning (str, 8+ chars)
    ])

    def mock_prompt(prompt_text, type=str, default=None):
        value = next(inputs, default or "")
        if type is int:
            return int(value)
        if "date" in prompt_text.lower():
            from datetime import date as _date
            return _date.fromisoformat(str(value))
        return value

    monkeypatch.setattr("click.prompt", mock_prompt)
    monkeypatch.setattr("click.confirm", lambda *a, **k: True)

    result = _invoke(
        runner, ["--format", "human", "add"]
    )
    assert result.exit_code == 0, result.output


def test_add_interactive_name_too_short(monkeypatch, runner):
    """Interactive add with short name raises ValidationError (line 223-227)."""

    monkeypatch.setattr("click.echo", lambda *a, **k: None)

    def mock_prompt(prompt_text, type=str, default=None):
        if "name" in prompt_text.lower():
            return "short"
        return default or ""

    monkeypatch.setattr("click.prompt", mock_prompt)

    result = _invoke(
        runner, ["--format", "human", "add"]
    )
    assert result.exit_code != 0
