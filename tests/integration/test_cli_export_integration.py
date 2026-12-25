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

from src.cli.main import cli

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
