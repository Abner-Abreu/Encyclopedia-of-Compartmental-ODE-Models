"""Integration tests for the export command: write error and human format branches.

Exercises the export command's error-handling paths including exporting to an
unwritable path and human-format rendering.
"""

import json
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from cli.main import cli

MODEL_A_JSON = (
    '{"name": "model_alpha_01",'
    '"situation": {"name": "sit_alpha", "description": "Alpha situation"},'
    '"article": {"name": "art_alpha", "author": "Test Author", "date": "2024-01-01"},'
    '"data": {"name": "dat_alpha", "place": "Lab A", "date": "2024-01-01", "source": "url-a"},'
    '"compartments": [{"name": "comp_a1", "expression": "dA/dt = -k*A"}],'
    '"params": [{"name": "param_a1", "linear": true, "symbol": "k",'
    '"meaning": "rate constant", "min_value": 0, "max_value": 100}]}'
)


@pytest.fixture
def runner():
    """Provide a Click CliRunner instance."""
    return CliRunner()


def _invoke_export(runner, output_path: str, fmt: str = "json"):
    """Invoke the export command."""
    args = ["--format", fmt, "export", "--output", output_path]
    return runner.invoke(cli, args)


def test_export_write_error(runner, tmp_path):
    """Exporting to an unwritable path returns a CLI error."""
    unwritable = tmp_path / "nonexistent_dir" / "export.json"
    result = _invoke_export(runner, str(unwritable))
    assert result.exit_code != 0
    output = json.loads(result.output)
    assert output["errors"]["error_code"] == "EXPORT_ERROR"


def test_export_human_format(runner, tmp_path):
    """Export with human format renders human output."""
    output_file = tmp_path / "export_human.json"
    result = _invoke_export(runner, str(output_file), fmt="human")
    assert result.exit_code == 0, result.output
    assert "Exported" in result.output


# ---------------------------------------------------------------------------
# Selective export integration tests
# ---------------------------------------------------------------------------


def test_export_single_model_integration(runner, tmp_path):
    """Export a single model by name (integration test)."""
    # Add two models
    runner.invoke(cli, ["--format", "json", "import", "data/import_example.json"])

    output_file = tmp_path / "export_single_int.json"
    result = runner.invoke(
        cli,
        [
            "--format",
            "json",
            "export",
            "sir_epidemiological_urban_population",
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
    assert data["models"][0]["name"] == "sir_epidemiological_urban_population"


def test_export_multiple_models_integration(runner, tmp_path):
    """Export multiple models by name (integration test)."""
    runner.invoke(cli, ["--format", "json", "import", "data/import_example.json"])

    output_file = tmp_path / "export_multi_int.json"
    result = runner.invoke(
        cli,
        [
            "--format",
            "json",
            "export",
            "sir_epidemiological_urban_population",
            "cstr_reactor_chemical_production",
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
    assert {m["name"] for m in data["models"]} == {
        "sir_epidemiological_urban_population",
        "cstr_reactor_chemical_production",
    }


def test_export_missing_model_skipped_integration(runner, tmp_path):
    """Export with non-existent model skips with warning (integration)."""
    runner.invoke(cli, ["--format", "json", "import", "data/import_example.json"])

    output_file = tmp_path / "export_partial_int.json"
    result = runner.invoke(
        cli,
        [
            "--format",
            "json",
            "export",
            "sir_epidemiological_urban_population",
            "nonexistent_model_xyz",
            "--output",
            str(output_file),
        ],
    )
    assert result.exit_code == 0, result.output

    output = json.loads(result.output)
    assert output["data"]["models_exported"] == 1
    assert "warnings" in output["data"]
    assert len(output["data"]["warnings"]) == 1

    with open(output_file, encoding="utf-8") as f:
        data = json.load(f)

    assert data["total_models"] == 1
    assert data["models"][0]["name"] == "sir_epidemiological_urban_population"


def test_export_duplicate_names_dedup_integration(runner, tmp_path):
    """Duplicate names in request are deduplicated (integration)."""
    runner.invoke(cli, ["--format", "json", "import", "data/import_example.json"])

    output_file = tmp_path / "export_dup_int.json"
    result = runner.invoke(
        cli,
        [
            "--format",
            "json",
            "export",
            "sir_epidemiological_urban_population",
            "sir_epidemiological_urban_population",
            "--output",
            str(output_file),
        ],
    )
    assert result.exit_code == 0, result.output

    output = json.loads(result.output)
    assert output["data"]["models_exported"] == 1


def test_export_human_format_with_warnings(runner, tmp_path):
    """Export human format prints warnings for missing models."""
    runner.invoke(cli, ["--format", "json", "import", "data/import_example.json"])

    output_file = tmp_path / "export_human_warn.json"
    result = runner.invoke(
        cli,
        [
            "--format",
            "human",
            "export",
            "sir_epidemiological_urban_population",
            "nonexistent_model_xyz",
            "--output",
            str(output_file),
        ],
    )
    assert result.exit_code == 0, result.output
    assert "Exported 1 model(s)" in result.output
    assert "nonexistent_model_xyz" in result.output
