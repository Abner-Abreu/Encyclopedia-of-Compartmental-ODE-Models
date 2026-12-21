"""Integration tests for the CLI group: no-subcommand, error rendering, handle_error.

Exercises the main CLI group's behavior when invoked without a subcommand,
and the handle_error function for JSON and human error rendering.
"""

import contextlib
import os
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner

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
from src.cli.errors import NotFoundError, ValidationError
from src.cli.main import cli, handle_error


@pytest.fixture(autouse=True)
def temp_database():
    """Reconfigure the global Peewee database to a temporary SQLite file."""
    import tempfile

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


# ---------------------------------------------------------------------------
# main / group: no-subcommand, error rendering, handle_error
# ---------------------------------------------------------------------------


def test_main_no_subcommand_prints_help(runner):
    """Invoking the CLI with no subcommand prints the help text."""
    result = runner.invoke(cli, [])
    assert result.exit_code == 0, result.output
    assert "encyclopedia" in result.output
    assert "add" in result.output


def test_handle_error_json():
    """handle_error renders JSON and returns the validation exit code."""
    exc = ValidationError("bad input", error_code="VALIDATION_ERROR")
    code = handle_error(exc, fmt="json", verbose=False)
    assert code == 2  # EXIT_VALIDATION


def test_handle_error_human():
    """handle_error renders human output and returns the not-found exit code."""
    exc = NotFoundError("missing", error_code="NOT_FOUND")
    code = handle_error(exc, fmt="human", verbose=False)
    assert code == 3  # EXIT_NOT_FOUND
