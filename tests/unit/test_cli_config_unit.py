"""Unit tests for src.cli.config uncovered lines.

Covers TOML configuration file loading (lines 59-66).
"""

import json

from cli.main import cli


def _invoke(runner, args):
    return runner.invoke(cli, args)


# ---------------------------------------------------------------------------
# config: TOML file loading
# ---------------------------------------------------------------------------


def test_config_with_toml_file(runner, tmp_path):
    """Passing --config with a valid TOML file loads values (lines 59-66)."""
    config_content = f"""
[database]
db_path = "{tmp_path / "test.db"}"

[cli]
default_format = "json"
max_results_per_page = 25
"""

    config_file = tmp_path / "config.toml"
    config_file.write_text(config_content, encoding="utf-8")

    result = _invoke(
        runner,
        ["--format", "json", "--config", str(config_file), "list"],
    )
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    assert output["meta"]["command"] == "list"
