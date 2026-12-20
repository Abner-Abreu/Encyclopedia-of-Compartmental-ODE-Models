"""Unit tests for src.cli.commands.export (lines 24-105).

Covers the full export command body including models with data.
"""

import json
import sys
import tempfile
import os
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

MODEL_JSON_WITH_DATA = (
    '{"name": "test_model_02",'
    '"situation": {"name": "sit_test_2", "description": "Second situation"},'
    '"article": {"name": "art_test_2", "author": "Author Two", "date": "2024-02-01"},'
    '"data": {"name": "dat_test_2", "place": "Lab", "date": "2024-02-01", "source": "url"},'
    '"compartments": [{"name": "comp_test_2", "expression": "dS/dt = -b*S*I"}],'
    '"params": [{"name": "param_test_2", "linear": false, "symbol": "beta",'
    '"meaning": "transmission rate"}]}'
)


def _invoke(runner, args):
    return runner.invoke(cli, args)


# ---------------------------------------------------------------------------
# export command: json format
# ---------------------------------------------------------------------------

def test_export_json_creates_file(runner, tmp_path):
    """Exporting models to JSON creates a valid file (lines 90-97, 99-103)."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON_WITH_DATA])

    output_file = tmp_path / "export.json"
    result = _invoke(
        runner, ["--format", "json", "export", "--output", str(output_file)]
    )
    assert result.exit_code == 0, result.output
    assert output_file.exists()

    with open(output_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert "exported_at" in data
    assert data["total_models"] == 2
    assert len(data["models"]) == 2


# ---------------------------------------------------------------------------
# export command: model with data
# ---------------------------------------------------------------------------

def test_export_includes_data_section(runner, tmp_path):
    """Exporting a model with data includes the data section (lines 81-87)."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON_WITH_DATA])

    output_file = tmp_path / "export_data.json"
    result = _invoke(
        runner, ["--format", "json", "export", "--output", str(output_file)]
    )
    assert result.exit_code == 0, result.output

    with open(output_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    model = data["models"][0]
    assert "data" in model
    assert model["data"]["name"] == "dat_test_2"
    assert model["data"]["place"] == "Lab"


# ---------------------------------------------------------------------------
# export command: human format
# ---------------------------------------------------------------------------

def test_export_human_format(runner, tmp_path):
    """Export with human format renders human output (line 105)."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])

    output_file = tmp_path / "export_human.json"
    result = _invoke(
        runner,
        ["--format", "human", "export", "--output", str(output_file)],
    )
    assert result.exit_code == 0, result.output
    assert "Exported" in result.output
