"""Unit tests for src.cli.commands.export (lines 24-105).

Covers the full export command body including models with data.
"""

import contextlib
import json
import os
import sys
import tempfile
from pathlib import Path

import pytest
from click.testing import CliRunner

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from cli.main import cli
from infrastructure.database.config import create_database
from infrastructure.database.tables import (
    Article,
    Compartment,
    Data,
    Model,
    ModelCompartment,
    ModelParam,
    Param,
    Situation,
    database_proxy,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(autouse=True)
def temp_database():
    """Reconfigure the Peewee database proxy to a temporary SQLite file."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    test_db = create_database(path)
    database_proxy.initialize(test_db)

    try:
        test_db.connect()
        test_db.create_tables(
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
        test_db.drop_tables(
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
        test_db.close()
        with contextlib.suppress(OSError):
            os.unlink(path)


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
    result = _invoke(runner, ["--format", "json", "export", "--output", str(output_file)])
    assert result.exit_code == 0, result.output
    assert output_file.exists()

    with open(output_file, encoding="utf-8") as f:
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
    result = _invoke(runner, ["--format", "json", "export", "--output", str(output_file)])
    assert result.exit_code == 0, result.output

    with open(output_file, encoding="utf-8") as f:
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


# ---------------------------------------------------------------------------
# export command: selective export (single model)
# ---------------------------------------------------------------------------


def test_export_single_model_json(runner, tmp_path):
    """Export a single model by name in JSON format."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON_WITH_DATA])

    output_file = tmp_path / "export_single.json"
    result = _invoke(
        runner,
        ["--format", "json", "export", "test_model_01", "--output", str(output_file)],
    )
    assert result.exit_code == 0, result.output

    output = json.loads(result.output)
    assert output["data"]["models_exported"] == 1

    with open(output_file, encoding="utf-8") as f:
        data = json.load(f)

    assert data["total_models"] == 1
    assert len(data["models"]) == 1
    assert data["models"][0]["name"] == "test_model_01"


def test_export_multiple_models_json(runner, tmp_path):
    """Export multiple models by name in JSON format."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON_WITH_DATA])

    output_file = tmp_path / "export_multiple.json"
    result = _invoke(
        runner,
        [
            "--format",
            "json",
            "export",
            "test_model_01",
            "test_model_02",
            "--output",
            str(output_file),
        ],
    )
    assert result.exit_code == 0, result.output

    output = json.loads(result.output)
    assert output["data"]["models_exported"] == 2

    with open(output_file, encoding="utf-8") as f:
        data = json.load(f)

    assert data["total_models"] == 2
    assert len(data["models"]) == 2
    assert {m["name"] for m in data["models"]} == {"test_model_01", "test_model_02"}


def test_export_missing_model_skipped_with_warning(runner, tmp_path):
    """Export with a non-existent model name skips it with a warning."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])

    output_file = tmp_path / "export_partial.json"
    result = _invoke(
        runner,
        [
            "--format",
            "json",
            "export",
            "test_model_01",
            "nonexistent_model",
            "--output",
            str(output_file),
        ],
    )
    assert result.exit_code == 0, result.output

    output = json.loads(result.output)
    assert output["data"]["models_exported"] == 1
    assert "warnings" in output["data"]
    assert len(output["data"]["warnings"]) == 1
    assert "nonexistent_model" in output["data"]["warnings"][0]

    with open(output_file, encoding="utf-8") as f:
        data = json.load(f)

    assert data["total_models"] == 1
    assert len(data["models"]) == 1
    assert data["models"][0]["name"] == "test_model_01"


def test_export_duplicate_names_deduplicated(runner, tmp_path):
    """Duplicate model names in request are deduplicated."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])

    output_file = tmp_path / "export_dup.json"
    result = _invoke(
        runner,
        [
            "--format",
            "json",
            "export",
            "test_model_01",
            "test_model_01",
            "--output",
            str(output_file),
        ],
    )
    assert result.exit_code == 0, result.output

    output = json.loads(result.output)
    assert output["data"]["models_exported"] == 1

    with open(output_file, encoding="utf-8") as f:
        data = json.load(f)

    assert data["total_models"] == 1


def test_export_invalid_name_format_raises_validation_error(runner, tmp_path):
    """Invalid model name format raises validation error."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])

    output_file = tmp_path / "export_invalid.json"
    result = _invoke(
        runner,
        ["--format", "json", "export", "invalid-name", "--output", str(output_file)],
    )
    assert result.exit_code == 2  # VALIDATION_ERROR
    output = json.loads(result.output)
    assert output["errors"]["error_code"] == "VALIDATION_ERROR"


def test_export_name_too_short_raises_validation_error(runner, tmp_path):
    """Model name too short raises validation error."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])

    output_file = tmp_path / "export_short.json"
    result = _invoke(
        runner,
        ["--format", "json", "export", "abc", "--output", str(output_file)],
    )
    assert result.exit_code == 2  # VALIDATION_ERROR
    output = json.loads(result.output)
    assert output["errors"]["error_code"] == "VALIDATION_ERROR"
