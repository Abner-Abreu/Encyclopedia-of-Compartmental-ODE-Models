"""Shared fixtures and helpers for CLI unit tests.

Provides a temporary SQLite database fixture and a Click CliRunner fixture
that all unit test modules can reuse.

The temporary database is bound to the :class:`~peewee.DatabaseProxy`
in :mod:`infrastructure.database.tables` so that all ORM model queries
during tests go to the temporary database, not a global singleton.
"""

import contextlib
import json
import os
import sys
import tempfile
from pathlib import Path

# Ensure the project root and src/ are importable.
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

import tkinter as tk

import pytest
from click.testing import CliRunner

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

TABLES = [
    Model,
    Compartment,
    Param,
    Article,
    Situation,
    Data,
    ModelCompartment,
    ModelParam,
]


@pytest.fixture(autouse=True)
def temp_database():
    """Reconfigure the Peewee database proxy to a temporary SQLite file."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    test_db = create_database(path)
    database_proxy.initialize(test_db)

    try:
        test_db.connect()
        test_db.create_tables(TABLES)
        yield
    finally:
        database_proxy.initialize(test_db)  # re-bind proxy in case a test overridden it
        test_db.drop_tables(TABLES)
        test_db.close()
        with contextlib.suppress(OSError):
            os.unlink(path)


@pytest.fixture
def runner():
    """Provide a Click CliRunner instance."""
    return CliRunner()


def parse_json_output(result) -> dict:
    """Parse Click runner output as JSON."""
    return json.loads(result.output)


# ---------------------------------------------------------------------------
# Shared Tk root for GUI tests (session-scoped to avoid Tcl corruption on Windows)
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session")
def root():
    """Create a single hidden Tk root window for the entire test session.

    Creating and destroying many Tk instances in one pytest process corrupts
    the Tcl interpreter on Windows ("tk.tcl couldn't be read" /
    "grab failed: another application has grab").  This fixture creates the
    root once, keeps it withdrawn, and destroys it only when the session ends.
    All GUI tests in tests/unit/ should use this shared fixture instead of
    creating their own root.
    """
    root = tk.Tk()
    root.withdraw()
    yield root
    root.destroy()
