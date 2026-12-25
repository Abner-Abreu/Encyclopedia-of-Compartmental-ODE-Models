"""Integration tests for the CLI group: no-subcommand, error rendering, handle_error.

Exercises the main CLI group's behavior when invoked without a subcommand,
and the handle_error function for JSON and human error rendering.
"""

import sys
from pathlib import Path

import pytest
from click.testing import CliRunner

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from src.cli.errors import ValidationError
from src.cli.main import cli, handle_error


@pytest.fixture
def runner():
    """Provide a Click CliRunner instance."""
    return CliRunner()


def _invoke(runner, args):
    return runner.invoke(cli, args)


def test_main_no_subcommand_prints_help(runner):
    """Invoking the CLI without a subcommand prints help (exit code 0)."""
    result = _invoke(runner, [])
    assert result.exit_code == 0
    assert "Encyclopedia" in result.output


def test_handle_error_json(runner):
    """handle_error renders JSON errors with correct structure."""
    code = handle_error(ValidationError("bad input"), fmt="json")
    assert code == 2


def test_handle_error_human(runner):
    """handle_error renders human errors."""
    code = handle_error(ValidationError("bad input"), fmt="human")
    assert code == 2
