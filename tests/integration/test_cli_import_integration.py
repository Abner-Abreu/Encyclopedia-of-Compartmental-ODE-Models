"""Integration tests for the import command: dry-run validation and human format branches.

Exercises the import command's error-handling paths including missing models key,
non-object models, missing model name, dry-run human format, and human-format success.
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


def _parse_json_output(result) -> dict:
    """Parse Click runner output as JSON."""
    return json.loads(result.output)


def _write_import_file(tmp_path, data):
    """Write an import JSON file and return its path."""
    import_file = tmp_path / "import_test.json"
    import_file.write_text(json.dumps(data), encoding="utf-8")
    return import_file


# ---------------------------------------------------------------------------
# import command: dry-run validation and human format branches
# ---------------------------------------------------------------------------

def test_import_dry_run_missing_models_key(runner, tmp_path):
    """Import --dry-run with no 'models' key raises IMPORT_ERROR."""
    import_file = _write_import_file(tmp_path, {"other": []})
    result = runner.invoke(
        cli, ["--format", "json", "import", str(import_file), "--dry-run"]
    )
    assert result.exit_code != 0
    output = _parse_json_output(result)
    assert output["errors"]["error_code"] == "IMPORT_ERROR"


def test_import_dry_run_models_not_objects(runner, tmp_path):
    """Import --dry-run with non-object models raises IMPORT_ERROR."""
    import_file = _write_import_file(tmp_path, {"models": ["not-an-object"]})
    result = runner.invoke(
        cli, ["--format", "json", "import", str(import_file), "--dry-run"]
    )
    assert result.exit_code != 0
    output = _parse_json_output(result)
    assert output["errors"]["error_code"] == "IMPORT_ERROR"


def test_import_dry_run_missing_model_name(runner, tmp_path):
    """Import --dry-run with a model missing a name raises IMPORT_ERROR."""
    import_file = _write_import_file(tmp_path, {"models": [{}]})
    result = runner.invoke(
        cli, ["--format", "json", "import", str(import_file), "--dry-run"]
    )
    assert result.exit_code != 0
    output = _parse_json_output(result)
    assert output["errors"]["error_code"] == "IMPORT_ERROR"


def test_import_dry_run_human_format(runner, tmp_path):
    """import --dry-run with --format human renders the human message."""
    import_file = _write_import_file(tmp_path, {"models": [json.loads(MODEL_A_JSON)]})
    result = runner.invoke(
        cli, ["--format", "human", "import", str(import_file), "--dry-run"]
    )
    assert result.exit_code == 0, result.output
    assert "validated" in result.output


def test_import_human_format(runner, tmp_path):
    """import with --format human renders the human success message."""
    import_file = _write_import_file(tmp_path, {"models": [json.loads(MODEL_A_JSON)]})
    result = runner.invoke(
        cli, ["--format", "human", "import", str(import_file)]
    )
    assert result.exit_code == 0, result.output
    assert "Imported" in result.output
