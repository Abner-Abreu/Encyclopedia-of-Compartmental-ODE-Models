"""Unit tests for src.cli.commands.list uncovered lines.

Covers the exception handling path when service.to_list raises.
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
# list command: service error
# ---------------------------------------------------------------------------


def test_list_service_error(monkeypatch, runner):
    """ListModelsUseCase.execute raising triggers CLIError."""
    from unittest.mock import MagicMock

    mock_container = MagicMock()
    mock_container.list_models.execute.side_effect = RuntimeError("Database connection failed")
    monkeypatch.setattr("cli.main.build_container", lambda db_path=None: mock_container)

    result = _invoke(runner, ["--format", "json", "list"])
    assert result.exit_code != 0
    output = json.loads(result.output)
    assert output["errors"]["error_code"] == "CLI_ERROR"
