"""Integration tests for CLI configuration loading from TOML files.

Exercises CLIConfig.load reading db_path, default_format, and max_results_per_page
from a TOML configuration file.
"""

import os
import sys
import tempfile
from pathlib import Path

import pytest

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
from src.cli.config import CLIConfig  # noqa: E402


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


# ---------------------------------------------------------------------------
# config: loading from a TOML file
# ---------------------------------------------------------------------------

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
