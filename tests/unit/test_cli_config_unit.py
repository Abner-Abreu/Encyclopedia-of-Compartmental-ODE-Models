"""Unit tests for src.cli.config uncovered lines.

Covers TOML configuration file loading (lines 59-66).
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
from src.cli.main import cli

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
