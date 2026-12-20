"""Unit tests for src.cli.config uncovered lines.

Covers TOML configuration file loading (lines 59-66).
"""

import json
import sys
import tempfile
import os
from pathlib import Path

import pytest
from click.testing import CliRunner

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


def _invoke(runner, args):
    return runner.invoke(cli, args)


# ---------------------------------------------------------------------------
# config: TOML file loading
# ---------------------------------------------------------------------------

def test_config_with_toml_file(runner, tmp_path):
    """Passing --config with a valid TOML file loads values (lines 59-66)."""
    config_content = '''
[database]
db_path = "%s"

[cli]
default_format = "json"
max_results_per_page = 25
''' % str(tmp_path / "test.db")

    config_file = tmp_path / "config.toml"
    config_file.write_text(config_content, encoding="utf-8")

    result = _invoke(
        runner,
        ["--format", "json", "--config", str(config_file), "list"],
    )
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    assert output["meta"]["command"] == "list"
