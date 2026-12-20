"""Integration tests for the delete command: not-found and dry-run branches.

Exercises the delete command's error-handling paths including deleting a
nonexistent model (JSON and human formats) and dry-run human output.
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


def _invoke_delete(runner, name: str, fmt: str = "json", extra=None):
    """Invoke the delete command."""
    args = ["--format", fmt, "delete", name]
    if extra:
        args.extend(extra)
    return runner.invoke(cli, args)


def _parse_json_output(result) -> dict:
    """Parse Click runner output as JSON."""
    return json.loads(result.output)


# ---------------------------------------------------------------------------
# delete command: not-found and dry-run human branches
# ---------------------------------------------------------------------------

def test_delete_nonexistent_model_json(runner):
    """Deleting a missing model returns NOT_FOUND (JSON format)."""
    result = _invoke_delete(runner, "nonexistent_model")
    assert result.exit_code != 0
    output = _parse_json_output(result)
    assert output["errors"]["error_code"] == "NOT_FOUND"


def test_delete_nonexistent_model_human(runner):
    """Deleting a missing model renders a human error."""
    result = _invoke_delete(runner, "nonexistent_model", fmt="human")
    assert result.exit_code != 0
    assert "MODEL_NOT_FOUND" in result.output or "not found" in result.output.lower()


def test_delete_dry_run_human_format(runner):
    """delete --dry-run with --format human renders the human message."""
    _invoke_add(runner, MODEL_A_JSON)
    result = runner.invoke(
        cli, ["--format", "human", "delete", "model_alpha_01", "--dry-run"]
    )
    assert result.exit_code == 0, result.output
    assert "would be deleted" in result.output
