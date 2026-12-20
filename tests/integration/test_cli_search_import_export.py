"""Integration tests for CLI Phase 2: search, import, export commands.

Tests the full CLI flow end-to-end using temporary SQLite databases,
including search filtering, JSON import, JSON export, and
import/export round-trip data preservation.
"""

import json
import os
import sys
import tempfile
from pathlib import Path

import pytest
from click.testing import CliRunner

# Ensure the project root and src/ are importable.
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


# ---------------------------------------------------------------------------
# Test data
# ---------------------------------------------------------------------------

MODEL_A_JSON = (
    '{"name": "model_alpha_01",'
    '"situation": {"name": "sit_alpha", "description": "Alpha situation"},'
    '"article": {"name": "art_alpha", "author": "Test Author", "date": "2024-01-01"},'
    '"data": {"name": "dat_alpha", "place": "Lab A", "date": "2024-01-01", "source": "url-a"},'
    '"compartments": [{"name": "comp_a1", "expression": "dA/dt = -k*A"}],'
    '"params": [{"name": "param_a1", "linear": true, "symbol": "k",'
    '"meaning": "rate constant", "min_value": 0, "max_value": 100}]}'
)

MODEL_B_JSON = (
    '{"name": "model_beta_02",'
    '"situation": {"name": "sit_beta", "description": "Beta situation"},'
    '"article": {"name": "art_beta", "author": "Author Two", "date": "2024-02-01"},'
    '"compartments": [{"name": "comp_beta_01", "expression": "dB/dt = -b*B*I"}],'
    '"params": [{"name": "param_b1", "linear": false, "symbol": "beta",'
    '"meaning": "transmission rate"}]}'
)

MODEL_C_JSON = (
    '{"name": "model_gamma_03",'
    '"situation": {"name": "sit_gamma", "description": "Gamma situation"},'
    '"article": {"name": "art_gamma", "author": "Third Author", "date": "2024-03-01"},'
    '"compartments": [{"name": "comp_gamma_01", "expression": "dC/dt = r*C*(1-C/K)"}],'
    '"params": [{"name": "param_c1", "linear": false, "symbol": "r",'
    '"meaning": "growth rate"}, {"name": "param_c2", "linear": false,'
    '"symbol": "K", "meaning": "carrying capacity"}]}'
)


def _invoke_add(runner, model_json: str, fmt: str = "json"):
    """Helper to invoke the add command (global --format before subcommand)."""
    return runner.invoke(
        cli, ["--format", fmt, "add", "--json", model_json]
    )


def _parse_json_output(result) -> dict:
    """Parse Click runner output as JSON."""
    return json.loads(result.output)


# ---------------------------------------------------------------------------
# search command
# ---------------------------------------------------------------------------

def test_search_name_filter_json(runner):
    """Search by name contains returns matching models as JSON."""
    _invoke_add(runner, MODEL_A_JSON)
    _invoke_add(runner, MODEL_B_JSON)
    _invoke_add(runner, MODEL_C_JSON)
    result = runner.invoke(
        cli, ["--format", "json", "search", "--name-contains", "alpha"]
    )
    assert result.exit_code == 0, result.output
    output = _parse_json_output(result)
    assert output["meta"]["command"] == "search"
    assert output["meta"]["total"] == 1
    assert output["data"][0]["name"] == "model_alpha_01"


def test_search_parameter_filter_json(runner):
    """Search by parameter name contains returns matching models."""
    _invoke_add(runner, MODEL_A_JSON)
    _invoke_add(runner, MODEL_B_JSON)
    result = runner.invoke(
        cli, ["--format", "json", "search", "--parameter-contains", "param_b"]
    )
    assert result.exit_code == 0, result.output
    output = _parse_json_output(result)
    assert output["meta"]["total"] == 1
    assert output["data"][0]["name"] == "model_beta_02"


def test_search_all_linear_filter_json(runner):
    """Search --all-linear returns only models with all linear parameters."""
    _invoke_add(runner, MODEL_A_JSON)   # all linear
    _invoke_add(runner, MODEL_B_JSON)   # not all linear
    _invoke_add(runner, MODEL_C_JSON)   # not all linear
    result = runner.invoke(
        cli, ["--format", "json", "search", "--all-linear"]
    )
    assert result.exit_code == 0, result.output
    output = _parse_json_output(result)
    assert output["meta"]["total"] == 1
    assert output["data"][0]["name"] == "model_alpha_01"


def test_search_compartment_filter_json(runner):
    """Search by compartment name contains returns matching models."""
    _invoke_add(runner, MODEL_A_JSON)
    _invoke_add(runner, MODEL_B_JSON)
    result = runner.invoke(
        cli, ["--format", "json", "search", "--compartment-contains", "comp_a"]
    )
    assert result.exit_code == 0, result.output
    output = _parse_json_output(result)
    assert output["meta"]["total"] == 1
    assert output["data"][0]["name"] == "model_alpha_01"


def test_search_article_filter_json(runner):
    """Search by article name contains returns matching models."""
    _invoke_add(runner, MODEL_A_JSON)
    _invoke_add(runner, MODEL_B_JSON)
    result = runner.invoke(
        cli, ["--format", "json", "search", "--article-contains", "art_beta"]
    )
    assert result.exit_code == 0, result.output
    output = _parse_json_output(result)
    assert output["meta"]["total"] == 1
    assert output["data"][0]["name"] == "model_beta_02"


def test_search_no_results_json(runner):
    """Search with no matches returns empty list."""
    _invoke_add(runner, MODEL_A_JSON)
    result = runner.invoke(
        cli, ["--format", "json", "search", "--name-contains", "nonexistent"]
    )
    assert result.exit_code == 0, result.output
    output = _parse_json_output(result)
    assert output["meta"]["total"] == 0
    assert output["data"] == []


# ---------------------------------------------------------------------------
# import command
# ---------------------------------------------------------------------------

def test_import_from_json_file_json(runner, tmp_path):
    """Import models from a JSON file via CLI."""
    import_file = tmp_path / "import_test.json"
    import_data = {
        "models": [
            json.loads(MODEL_A_JSON),
            json.loads(MODEL_B_JSON),
        ]
    }
    import_file.write_text(json.dumps(import_data), encoding="utf-8")

    result = runner.invoke(
        cli, ["--format", "json", "import", str(import_file)]
    )
    assert result.exit_code == 0, result.output
    output = _parse_json_output(result)
    assert output["meta"]["command"] == "import"
    assert output["data"]["status"] == "imported"

    # Verify both models were imported
    result = runner.invoke(cli, ["--format", "json", "list"])
    output = _parse_json_output(result)
    assert output["meta"]["total"] == 2


def test_import_dry_run_json(runner, tmp_path):
    """Import --dry-run validates without persisting."""
    import_file = tmp_path / "import_dry.json"
    import_data = {"models": [json.loads(MODEL_A_JSON)]}
    import_file.write_text(json.dumps(import_data), encoding="utf-8")

    result = runner.invoke(
        cli, ["--format", "json", "import", str(import_file), "--dry-run"]
    )
    assert result.exit_code == 0, result.output
    output = _parse_json_output(result)
    assert output["data"]["dry_run"] is True

    # Verify nothing was persisted
    result = runner.invoke(cli, ["--format", "json", "list"])
    output = _parse_json_output(result)
    assert output["meta"]["total"] == 0


def test_import_invalid_file(runner):
    """Import from a non-existent file fails."""
    result = runner.invoke(
        cli, ["--format", "json", "import", "/nonexistent/path.json"]
    )
    assert result.exit_code != 0


def test_import_malformed_json(runner, tmp_path):
    """Import from a malformed JSON file fails."""
    import_file = tmp_path / "bad.json"
    import_file.write_text("not valid json", encoding="utf-8")

    result = runner.invoke(
        cli, ["--format", "json", "import", str(import_file)]
    )
    assert result.exit_code != 0


# ---------------------------------------------------------------------------
# export command
# ---------------------------------------------------------------------------

def test_export_to_json_file_json(runner, tmp_path):
    """Export all models to a JSON file."""
    _invoke_add(runner, MODEL_A_JSON)
    _invoke_add(runner, MODEL_B_JSON)

    export_file = tmp_path / "export_test.json"
    result = runner.invoke(
        cli, ["--format", "json", "export", "--output", str(export_file)]
    )
    assert result.exit_code == 0, result.output
    output = _parse_json_output(result)
    assert output["meta"]["command"] == "export"
    assert output["data"]["models_exported"] == 2

    # Verify the exported file contents
    exported = json.loads(export_file.read_text(encoding="utf-8"))
    assert exported["total_models"] == 2
    assert len(exported["models"]) == 2
    names = [m["name"] for m in exported["models"]]
    assert "model_alpha_01" in names
    assert "model_beta_02" in names


def test_export_empty_database_json(runner, tmp_path):
    """Export when no models exist produces empty file."""
    export_file = tmp_path / "export_empty.json"
    result = runner.invoke(
        cli, ["--format", "json", "export", "--output", str(export_file)]
    )
    assert result.exit_code == 0, result.output
    output = _parse_json_output(result)
    assert output["data"]["models_exported"] == 0

    exported = json.loads(export_file.read_text(encoding="utf-8"))
    assert exported["total_models"] == 0
    assert exported["models"] == []


def test_export_missing_output_option(runner):
    """Export without --output fails."""
    result = runner.invoke(cli, ["--format", "json", "export"])
    assert result.exit_code != 0


# ---------------------------------------------------------------------------
# Import/export round-trip
# ---------------------------------------------------------------------------

def test_import_export_round_trip_preserves_data(runner, tmp_path):
    """Import then export preserves all model data."""
    # Add models via CLI
    _invoke_add(runner, MODEL_A_JSON)
    _invoke_add(runner, MODEL_B_JSON)
    _invoke_add(runner, MODEL_C_JSON)

    # Export to file
    export_file = tmp_path / "roundtrip.json"
    result = runner.invoke(
        cli, ["--format", "json", "export", "--output", str(export_file)]
    )
    assert result.exit_code == 0, result.output

    # Read exported data
    exported = json.loads(export_file.read_text(encoding="utf-8"))
    assert exported["total_models"] == 3

    # Clear database by deleting all models
    for m in exported["models"]:
        runner.invoke(
            cli, ["--format", "json", "delete", m["name"], "--confirm-auto"]
        )

    # Verify database is empty
    result = runner.invoke(cli, ["--format", "json", "list"])
    output = _parse_json_output(result)
    assert output["meta"]["total"] == 0

    # Re-import from exported file
    result = runner.invoke(
        cli, ["--format", "json", "import", str(export_file)]
    )
    assert result.exit_code == 0, result.output

    # Verify all models are back
    result = runner.invoke(cli, ["--format", "json", "list"])
    output = _parse_json_output(result)
    assert output["meta"]["total"] == 3
    names = [m["name"] for m in output["data"]]
    assert "model_alpha_01" in names
    assert "model_beta_02" in names
    assert "model_gamma_03" in names


def test_import_export_round_trip_detail_preservation(runner, tmp_path):
    """Round-trip preserves model details (compartments, params, article, data)."""
    _invoke_add(runner, MODEL_A_JSON)

    export_file = tmp_path / "detail_roundtrip.json"
    runner.invoke(
        cli, ["--format", "json", "export", "--output", str(export_file)]
    )

    # View original model details
    result = runner.invoke(
        cli, ["--format", "json", "view", "model_alpha_01"]
    )
    original = _parse_json_output(result)["data"]

    # Delete and re-import
    runner.invoke(
        cli, ["--format", "json", "delete", "model_alpha_01", "--confirm-auto"]
    )
    runner.invoke(
        cli, ["--format", "json", "import", str(export_file)]
    )

    # View re-imported model details
    result = runner.invoke(
        cli, ["--format", "json", "view", "model_alpha_01"]
    )
    reimported = _parse_json_output(result)["data"]

    # Compare key details
    assert reimported["name"] == original["name"]
    assert reimported["article"]["name"] == original["article"]["name"]
    assert reimported["article"]["author"] == original["article"]["author"]
    assert reimported["situation"]["name"] == original["situation"]["name"]
    assert len(reimported["compartments"]) == len(original["compartments"])
    assert reimported["compartments"][0]["name"] == original["compartments"][0]["name"]
    assert reimported["compartments"][0]["expression"] == original["compartments"][0]["expression"]
    assert len(reimported["params"]) == len(original["params"])
    assert reimported["params"][0]["name"] == original["params"][0]["name"]
    assert reimported["params"][0]["symbol"] == original["params"][0]["symbol"]
    assert reimported["params"][0]["linear"] == original["params"][0]["linear"]


# ---------------------------------------------------------------------------
# Phase 3: Dual-Interface Rendering verification
# ---------------------------------------------------------------------------

def _assert_valid_json_output(result, expected_command: str):
    """Assert that CLI output is valid JSON with meta/data/errors structure."""
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    assert "meta" in output, f"Missing 'meta' key in output: {output}"
    assert "data" in output, f"Missing 'data' key in output: {output}"
    assert "errors" in output, f"Missing 'errors' key in output: {output}"
    assert output["meta"]["command"] == expected_command, \
        f"Expected command '{expected_command}', got '{output['meta']['command']}'"


def test_every_command_add_json_format(runner):
    """add command produces valid JSON with --format json."""
    result = runner.invoke(
        cli, ["--format", "json", "add", "--json", MODEL_A_JSON]
    )
    _assert_valid_json_output(result, "add")
    output = json.loads(result.output)
    assert output["data"]["name"] == "model_alpha_01"
    assert output["data"]["status"] == "created"


def test_every_command_list_json_format(runner):
    """list command produces valid JSON with --format json."""
    _invoke_add(runner, MODEL_A_JSON)
    _invoke_add(runner, MODEL_B_JSON)
    result = runner.invoke(cli, ["--format", "json", "list"])
    _assert_valid_json_output(result, "list")
    output = json.loads(result.output)
    assert output["meta"]["total"] == 2
    assert len(output["data"]) == 2


def test_every_command_view_json_format(runner):
    """view command produces valid JSON with --format json."""
    _invoke_add(runner, MODEL_A_JSON)
    result = runner.invoke(
        cli, ["--format", "json", "view", "model_alpha_01"]
    )
    _assert_valid_json_output(result, "view")
    output = json.loads(result.output)
    assert output["data"]["name"] == "model_alpha_01"
    assert output["data"]["article"]["name"] == "art_alpha"
    assert output["data"]["situation"]["name"] == "sit_alpha"


def test_every_command_delete_json_format(runner):
    """delete command produces valid JSON with --format json."""
    _invoke_add(runner, MODEL_A_JSON)
    result = runner.invoke(
        cli, ["--format", "json", "delete", "model_alpha_01", "--confirm-auto"]
    )
    _assert_valid_json_output(result, "delete")
    output = json.loads(result.output)
    assert output["data"]["name"] == "model_alpha_01"
    assert output["data"]["status"] == "deleted"


def test_every_command_search_json_format(runner):
    """search command produces valid JSON with --format json."""
    _invoke_add(runner, MODEL_A_JSON)
    _invoke_add(runner, MODEL_B_JSON)
    result = runner.invoke(
        cli, ["--format", "json", "search", "--name-contains", "alpha"]
    )
    _assert_valid_json_output(result, "search")
    output = json.loads(result.output)
    assert output["meta"]["total"] == 1


def test_every_command_import_json_format(runner, tmp_path):
    """import command produces valid JSON with --format json."""
    import_file = tmp_path / "import_verify.json"
    import_data = {"models": [json.loads(MODEL_A_JSON)]}
    import_file.write_text(json.dumps(import_data), encoding="utf-8")

    result = runner.invoke(
        cli, ["--format", "json", "import", str(import_file)]
    )
    _assert_valid_json_output(result, "import")
    output = json.loads(result.output)
    assert output["data"]["status"] == "imported"


def test_every_command_export_json_format(runner, tmp_path):
    """export command produces valid JSON with --format json."""
    _invoke_add(runner, MODEL_A_JSON)

    export_file = tmp_path / "export_verify.json"
    result = runner.invoke(
        cli, ["--format", "json", "export", "--output", str(export_file)]
    )
    _assert_valid_json_output(result, "export")
    output = json.loads(result.output)
    assert output["data"]["models_exported"] == 1


def test_json_error_output_structure(runner):
    """Error responses produce valid JSON with error_code and message."""
    result = runner.invoke(
        cli, ["--format", "json", "view", "nonexistent_model"]
    )
    assert result.exit_code != 0
    output = json.loads(result.output)
    assert "meta" in output
    assert "data" in output
    assert "errors" in output
    assert output["errors"] is not None
    assert "error_code" in output["errors"]
    assert "message" in output["errors"]


def test_human_format_all_commands(runner):
    """All commands produce human-readable output with --format human."""
    _invoke_add(runner, MODEL_A_JSON)

    # add (human)
    result = runner.invoke(
        cli, ["--format", "human", "add", "--json", MODEL_B_JSON]
    )
    assert result.exit_code == 0, result.output
    assert "model_beta_02" in result.output

    # list (human)
    result = runner.invoke(cli, ["--format", "human", "list"])
    assert result.exit_code == 0, result.output
    assert "model_alpha_01" in result.output

    # view (human)
    result = runner.invoke(
        cli, ["--format", "human", "view", "model_alpha_01"]
    )
    assert result.exit_code == 0, result.output
    assert "model_alpha_01" in result.output

    # delete (human)
    result = runner.invoke(
        cli, ["--format", "human", "delete", "model_alpha_01", "--confirm-auto"]
    )
    assert result.exit_code == 0, result.output
    assert "model_alpha_01" in result.output

    # search (human)
    result = runner.invoke(
        cli, ["--format", "human", "search", "--name-contains", "beta"]
    )
    assert result.exit_code == 0, result.output
    assert "model_beta_02" in result.output


# ---------------------------------------------------------------------------
# Phase 4: AI Agent Optimizations verification
# ---------------------------------------------------------------------------

def test_help_json_output(runner):
    """--help-json outputs machine-readable command discovery."""
    result = runner.invoke(cli, ["--help-json"])
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    assert "command" in output
    assert output["command"] == "encyclopedia"
    assert "commands" in output
    assert "add" in output["commands"]
    assert "list" in output["commands"]
    assert "view" in output["commands"]
    assert "delete" in output["commands"]
    assert "search" in output["commands"]
    assert "import" in output["commands"]
    assert "export" in output["commands"]
    # Each command should have help text and params
    assert "help" in output["commands"]["add"]
    assert "params" in output["commands"]["add"]
    param_names = [p["name"] for p in output["commands"]["add"]["params"]]
    assert "json_input" in param_names or "json" in param_names
    assert "dry_run" in param_names or "dry-run" in param_names


def test_dry_run_delete_json(runner):
    """delete --dry-run validates without persisting (JSON output)."""
    _invoke_add(runner, MODEL_A_JSON)

    result = runner.invoke(
        cli, ["--format", "json", "delete", "model_alpha_01", "--dry-run"]
    )
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    assert output["data"]["dry_run"] is True
    assert output["data"]["name"] == "model_alpha_01"

    # Verify model still exists (not persisted)
    result = runner.invoke(cli, ["--format", "json", "list"])
    output = json.loads(result.output)
    assert output["meta"]["total"] == 1


def test_dry_run_add_json(runner):
    """add --dry-run validates without persisting (JSON output)."""
    result = runner.invoke(
        cli, ["--format", "json", "add", "--json", MODEL_A_JSON, "--dry-run"]
    )
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    assert output["data"]["name"] == "model_alpha_01"

    # Verify model was NOT persisted
    result = runner.invoke(cli, ["--format", "json", "list"])
    output = json.loads(result.output)
    assert output["meta"]["total"] == 0


def test_confirm_auto_delete_json(runner):
    """delete --confirm-auto skips confirmation (JSON output)."""
    _invoke_add(runner, MODEL_A_JSON)

    result = runner.invoke(
        cli, ["--format", "json", "delete", "model_alpha_01", "--confirm-auto"]
    )
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    assert output["data"]["status"] == "deleted"

    # Verify model is gone
    result = runner.invoke(cli, ["--format", "json", "list"])
    output = json.loads(result.output)
    assert output["meta"]["total"] == 0


def test_ai_agent_full_workflow_json_only(runner, tmp_path):
    """AI agent can complete a full workflow using JSON output only.

    Workflow:
      1. add --json (non-interactive creation)
      2. list --format json (discovery)
      3. view --format json (inspect details)
      4. export --output file --format json (backup)
      5. import file --format json (restore)
      6. delete --confirm-auto --format json (cleanup)
    """
    # Step 1: Add a model via JSON
    result = runner.invoke(
        cli, ["--format", "json", "add", "--json", MODEL_A_JSON]
    )
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    assert output["data"]["status"] == "created"

    # Step 2: List models via JSON
    result = runner.invoke(cli, ["--format", "json", "list"])
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    assert output["meta"]["total"] == 1
    assert output["data"][0]["name"] == "model_alpha_01"

    # Step 3: View model details via JSON
    result = runner.invoke(
        cli, ["--format", "json", "view", "model_alpha_01"]
    )
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    assert output["data"]["name"] == "model_alpha_01"
    assert output["data"]["article"]["name"] == "art_alpha"

    # Step 4: Export via JSON
    export_file = tmp_path / "ai_workflow.json"
    result = runner.invoke(
        cli, ["--format", "json", "export", "--output", str(export_file)]
    )
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    assert output["data"]["models_exported"] == 1

    # Step 5: Delete and re-import (round-trip)
    result = runner.invoke(
        cli, ["--format", "json", "delete", "model_alpha_01", "--confirm-auto"]
    )
    assert result.exit_code == 0, result.output

    result = runner.invoke(cli, ["--format", "json", "list"])
    output = json.loads(result.output)
    assert output["meta"]["total"] == 0

    result = runner.invoke(
        cli, ["--format", "json", "import", str(export_file)]
    )
    assert result.exit_code == 0, result.output

    result = runner.invoke(cli, ["--format", "json", "list"])
    output = json.loads(result.output)
    assert output["meta"]["total"] == 1
    assert output["data"][0]["name"] == "model_alpha_01"

    # Step 6: Cleanup
    result = runner.invoke(
        cli, ["--format", "json", "delete", "model_alpha_01", "--confirm-auto"]
    )
    assert result.exit_code == 0, result.output
