"""Unit tests for src.cli.main uncovered lines.

Covers error handling in EncycloGroup.invoke, handle_error,
--help-json output, no-subcommand behavior, and main().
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
from src.cli.main import cli, main, handle_error, EXIT_SUCCESS  # noqa: E402
from src.cli.errors import ValidationError, NotFoundError, CLIError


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


def _invoke(runner, args):
    return runner.invoke(cli, args)


# ---------------------------------------------------------------------------
# main: --help-json
# ---------------------------------------------------------------------------

def test_help_json_output(runner):
    """--help-json outputs machine-readable command discovery (lines 217-241)."""
    result = _invoke(runner, ["--help-json"])
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    assert output["command"] == "encyclopedia"
    assert "commands" in output
    assert "add" in output["commands"]
    assert "list" in output["commands"]


# ---------------------------------------------------------------------------
# main: no subcommand
# ---------------------------------------------------------------------------

def test_no_subcommand_shows_help(runner):
    """Invoking CLI with no subcommand shows help (lines 244-245)."""
    result = _invoke(runner, [])
    assert result.exit_code == 0
    assert "encyclopedia" in result.output.lower()


# ---------------------------------------------------------------------------
# main: main() function
# ---------------------------------------------------------------------------

def test_main_returns_success(monkeypatch):
    """main() returns EXIT_SUCCESS when CLI runs without error (lines 295-298)."""
    monkeypatch.setattr("sys.argv", ["encyclopedia"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == EXIT_SUCCESS


# ---------------------------------------------------------------------------
# handle_error: all exception types
# ---------------------------------------------------------------------------

def test_handle_error_validation():
    """handle_error with ValidationError returns exit code 2 (line 134)."""
    exc = ValidationError("bad input")
    code = handle_error(exc, fmt="json", verbose=False)
    assert code == 2


def test_handle_error_not_found():
    """handle_error with NotFoundError returns exit code 3 (line 137)."""
    exc = NotFoundError("not found")
    code = handle_error(exc, fmt="json", verbose=False)
    assert code == 3


def test_handle_error_cli_error():
    """handle_error with CLIError returns exit code 1 (line 140)."""
    exc = CLIError("some error")
    code = handle_error(exc, fmt="json", verbose=False)
    assert code == 1


def test_handle_error_generic_exception():
    """handle_error with a generic Exception returns exit code 1 (line 143)."""
    exc = RuntimeError("unexpected")
    code = handle_error(exc, fmt="json", verbose=False)
    assert code == 1


# ---------------------------------------------------------------------------
# EncycloGroup.invoke error handling
# ---------------------------------------------------------------------------

def test_invoke_validation_error(monkeypatch, runner):
    """EncycloGroup.invoke handling ValidationError (lines 74-75)."""

    def mock_callback(ctx):
        raise ValidationError("validation failed")

    add_cmd = cli.commands["add"]
    monkeypatch.setattr(add_cmd, "callback", mock_callback)

    result = _invoke(
        runner, ["--format", "json", "add", "--json", '{"name": "x"}']
    )
    assert result.exit_code != 0


def test_invoke_cli_error(monkeypatch, runner):
    """EncycloGroup.invoke handling CLIError (lines 83-84)."""

    def mock_callback(ctx):
        raise CLIError("cli error", error_code="CUSTOM_ERROR")

    add_cmd = cli.commands["add"]
    monkeypatch.setattr(add_cmd, "callback", mock_callback)

    result = _invoke(
        runner, ["--format", "json", "add", "--json", '{"name": "x"}']
    )
    assert result.exit_code != 0


def test_invoke_human_error_format(monkeypatch, runner):
    """EncycloGroup.invoke rendering human error (line 89)."""

    def mock_callback(ctx):
        raise NotFoundError("not found")

    import src.cli.main as main_mod
    add_cmd = cli.commands["add"]
    monkeypatch.setattr(add_cmd, "callback", mock_callback)

    result = _invoke(
        runner, ["--format", "human", "add", "--json", '{"name": "x"}']
    )
    assert result.exit_code != 0
