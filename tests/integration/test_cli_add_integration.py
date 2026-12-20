"""Integration tests for the add command: validation, error, and dry-run branches.

Exercises the add command's error-handling paths including invalid dates,
invalid JSON input, dry-run human format, duplicate models, and missing/too-short names.
"""

import json
import os
import sys
import tempfile
from pathlib import Path

import pytest
from click.testing import CliRunner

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


MODEL_A_JSON = (
    '{"name": "model_alpha_01",'
    '"situation": {"name": "sit_alpha", "description": "Alpha situation"},'
    '"article": {"name": "art_alpha", "author": "Test Author", "date": "2024-01-01"},'
    '"data": {"name": "dat_alpha", "place": "Lab A", "date": "2024-01-01", "source": "url-a"},'
    '"compartments": [{"name": "comp_a1", "expression": "dA/dt = -k*A"}],'
    '"params": [{"name": "param_a1", "linear": true, "symbol": "k",'
    '"meaning": "rate constant", "min_value": 0, "max_value": 100}]}'
)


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


def _invoke_add(runner, model_json: str, fmt: str = "json", extra=None):
    """Invoke the add command."""
    args = ["--format", fmt, "add", "--json", model_json]
    if extra:
        args.extend(extra)
    return runner.invoke(cli, args)


def _parse_json_output(result) -> dict:
    """Parse Click runner output as JSON."""
    return json.loads(result.output)


# ---------------------------------------------------------------------------
# add command: validation / error / dry-run branches
# ---------------------------------------------------------------------------

def test_add_invalid_date(runner):
    """An invalid article date raises a validation error (add.py _parse_date)."""
    bad_date = (
        '{"name": "model_alpha_01",'
        '"situation": {"name": "sit_alpha", "description": "s"},'
        '"article": {"name": "art_alpha", "author": "Author", "date": "not-a-date"},'
        '"compartments": [{"name": "comp_a1", "expression": "dx"}],'
        '"params": [{"name": "param_a1", "linear": true, "symbol": "k", "meaning": "m"}]}'
    )
    result = _invoke_add(runner, bad_date)
    assert result.exit_code != 0
    output = _parse_json_output(result)
    assert output["errors"]["error_code"] == "VALIDATION_ERROR"


def test_add_invalid_json_input(runner):
    """Invalid JSON string passed to --json raises a validation error."""
    result = runner.invoke(
        cli, ["--format", "json", "add", "--json", "not valid json"]
    )
    assert result.exit_code != 0
    output = _parse_json_output(result)
    assert output["errors"]["error_code"] == "VALIDATION_ERROR"


def test_add_dry_run_human_format(runner):
    """add --dry-run with --format human renders the human message."""
    result = runner.invoke(
        cli, ["--format", "human", "add", "--json", MODEL_A_JSON, "--dry-run"]
    )
    assert result.exit_code == 0, result.output
    assert "would be created" in result.output


def test_add_duplicate_model(runner):
    """Adding the same model twice raises MODEL_EXISTS on the second attempt."""
    _invoke_add(runner, MODEL_A_JSON)
    result = _invoke_add(runner, MODEL_A_JSON)
    assert result.exit_code != 0
    output = _parse_json_output(result)
    assert output["errors"]["error_code"] == "MODEL_EXISTS"


def test_add_missing_name(runner):
    """Add with an empty model name raises MISSING_NAME."""
    result = runner.invoke(
        cli, ["--format", "json", "add", "--json", '{"name": ""}']
    )
    assert result.exit_code != 0
    output = _parse_json_output(result)
    assert output["errors"]["error_code"] == "VALIDATION_ERROR"


def test_add_name_too_short(runner):
    """Add with a name shorter than 8 chars raises a validation error."""
    result = runner.invoke(
        cli, ["--format", "json", "add", "--json", '{"name": "abc"}']
    )
    assert result.exit_code != 0
    output = _parse_json_output(result)
    assert output["errors"]["error_code"] == "VALIDATION_ERROR"
