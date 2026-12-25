"""Integration tests for the import command: dry-run validation and human format branches.

Exercises the import command's error-handling paths including missing models key,
non-object models, missing model name, dry-run human format, and human-format success.
"""

import json
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from src.cli.main import cli

MODEL_A_JSON = (
    '{"name": "model_alpha_01",'
    '"situation": {"name": "sit_alpha", "description": "Alpha situation"},'
    '"article": {"name": "art_alpha", "author": "Test Author", "date": "2024-01-01"},'
    '"compartments": [{"name": "comp_alpha_01", "expression": "dA/dt = -k*A"}],'
    '"params": [{"name": "param_alpha_01", "linear": true, "symbol": "k",'
    '"meaning": "rate constant", "min_value": 0, "max_value": 100}]}'
)


@pytest.fixture
def runner():
    """Provide a Click CliRunner instance."""
    return CliRunner()


def _invoke_import(runner, filepath: str, fmt: str = "json", extra=None):
    """Invoke the import command."""
    args = ["--format", fmt, "import", filepath]
    if extra:
        args.extend(extra)
    return runner.invoke(cli, args)


def _parse_json_output(result) -> dict:
    """Parse Click runner output as JSON."""
    return json.loads(result.output)


# ---------------------------------------------------------------------------
# import command: dry-run validation and human format branches
# ---------------------------------------------------------------------------


def test_import_dry_run_missing_models_key(runner, tmp_path):
    """Import JSON missing 'models' key returns validation error (dry-run)."""
    import_file = tmp_path / "import_missing_models.json"
    import_file.write_text('{"not_models": []}', encoding="utf-8")
    result = runner.invoke(
        cli,
        ["--format", "json", "import", str(import_file), "--dry-run"],
    )
    assert result.exit_code != 0
    output = _parse_json_output(result)
    assert output["errors"]["error_code"] == "IMPORT_ERROR"


def test_import_dry_run_models_not_objects(runner, tmp_path):
    """Import with non-object models raises validation error (dry-run)."""
    import_file = tmp_path / "import_not_objects.json"
    import_file.write_text('{"models": ["not", "objects"]}', encoding="utf-8")
    result = runner.invoke(
        cli,
        ["--format", "json", "import", str(import_file), "--dry-run"],
    )
    assert result.exit_code != 0
    output = _parse_json_output(result)
    assert output["errors"]["error_code"] == "IMPORT_ERROR"


def test_import_dry_run_missing_model_name(runner, tmp_path):
    """Import model missing name raises validation error (dry-run)."""
    import_file = tmp_path / "import_missing_name.json"
    import_file.write_text('{"models": [{"situation": {}}]}', encoding="utf-8")
    result = runner.invoke(
        cli,
        ["--format", "json", "import", str(import_file), "--dry-run"],
    )
    assert result.exit_code != 0
    output = _parse_json_output(result)
    assert output["errors"]["error_code"] == "IMPORT_ERROR"


def test_import_dry_run_human_format(runner, tmp_path):
    """Import --dry-run with human format renders human message."""
    import_file = tmp_path / "import_dry_run.json"
    import_file.write_text('{"models": [' + MODEL_A_JSON + "]}", encoding="utf-8")
    result = runner.invoke(cli, ["--format", "human", "import", str(import_file), "--dry-run"])
    assert result.exit_code == 0, result.output
    assert "[DRY-RUN]" in result.output


def test_import_human_format(runner, tmp_path):
    """Import with human format renders success message."""
    import_file = tmp_path / "import_human.json"
    import_data = {"models": [json.loads(MODEL_A_JSON)]}
    import_file.write_text(json.dumps(import_data), encoding="utf-8")
    result = runner.invoke(cli, ["--format", "human", "import", str(import_file)])
    assert result.exit_code == 0, result.output
    assert "imported" in result.output.lower() or "created" in result.output.lower()
