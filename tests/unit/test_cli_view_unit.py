"""Unit tests for src.cli.commands.view uncovered lines.

Covers human format output and the CLIError exception path.
"""

import json

from cli.main import cli

MODEL_JSON = (
    '{"name": "test_model_01",'
    '"situation": {"name": "sit_test", "description": "Test situation"},'
    '"article": {"name": "art_test", "author": "Test Author", "date": "2024-01-01"},'
    '"compartments": [{"name": "comp_test", "expression": "dC/dt = -k*C"}],'
    '"params": [{"name": "param_test", "linear": true, "symbol": "k",'
    '"meaning": "rate constant", "min_value": 0, "max_value": 100}]}'
)


def _invoke(runner, args):
    return runner.invoke(cli, args)


# ---------------------------------------------------------------------------
# view command: human format
# ---------------------------------------------------------------------------


def test_view_human_format(runner):
    """View with human format renders human output (line 37)."""
    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])

    result = _invoke(runner, ["--format", "human", "view", "test_model_01"])
    assert result.exit_code == 0, result.output
    assert "test_model_01" in result.output


# ---------------------------------------------------------------------------
# view command: service error (non-ValueError)
# ---------------------------------------------------------------------------


def test_view_service_error(monkeypatch, runner):
    """GetModelDetailsUseCase.execute raising a non-ValueError triggers CLIError."""
    from unittest.mock import MagicMock

    _invoke(runner, ["--format", "json", "add", "--json", MODEL_JSON])

    mock_container = MagicMock()
    mock_container.get_model_details.execute.side_effect = RuntimeError("Database error")
    monkeypatch.setattr("cli.main.build_container", lambda db_path=None: mock_container)

    result = _invoke(runner, ["--format", "json", "view", "test_model_01"])
    assert result.exit_code != 0
    output = json.loads(result.output)
    assert output["errors"]["error_code"] == "CLI_ERROR"
