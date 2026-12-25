"""Integration tests for CLI configuration loading from TOML files.

Exercises CLIConfig.load reading db_path, default_format, and max_results_per_page
from a TOML configuration file.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from src.cli.config import CLIConfig


def test_cli_config_load_from_toml(tmp_path):
    """CLIConfig.load reads db_path, default_format and max_results from TOML."""
    db_path = (tmp_path / "encyclopedia.db").as_posix()
    config_file = tmp_path / "config.toml"
    config_file.write_text(
        '[database]\ndb_path = "'
        + db_path
        + '"\n[cli]\ndefault_format = "json"\nmax_results_per_page = 25\n',
        encoding="utf-8",
    )
    cfg = CLIConfig.load(config_path=str(config_file))
    assert cfg.default_format == "json"
    assert cfg.max_results_per_page == 25
    assert db_path in cfg.db_path
