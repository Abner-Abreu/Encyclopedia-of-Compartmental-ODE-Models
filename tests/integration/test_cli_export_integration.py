"""Integration tests for the export command: write error and human format branches.

Exercises the export command's error-handling paths including exporting to an
unwritable path and human-format rendering.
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
# export command: write error and human format branches
# ---------------------------------------------------------------------------

def test_export_write_error(runner, tmp_path):
    """Exporting to an unwritable path raises EXPORT_ERROR."""
    bad_output = tmp_path / "nonexistent_dir" / "out.json"
    result = runner.invoke(
        cli, ["--format", "json", "export", "--output", str(bad_output)]
    )
    assert result.exit_code != 0
    output = _parse_json_output(result)
    assert output["errors"]["error_code"] == "EXPORT_ERROR"


def test_export_human_format(runner, tmp_path):
    """export with --format human renders the human success message."""
    _invoke_add(runner, MODEL_A_JSON)
    output_file = tmp_path / "out.json"
    result = runner.invoke(
        cli, ["--format", "human", "export", "--output", str(output_file)]
    )
    assert result.exit_code == 0, result.output
    assert "Exported" in result.output
