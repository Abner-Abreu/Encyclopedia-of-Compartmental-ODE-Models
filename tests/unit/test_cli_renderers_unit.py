"""Unit tests for src.cli.renderers human and json uncovered lines.

Covers human.py fallback print branches (console=None) and json.py
data section + verbose error paths.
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
from src.cli.renderers import human
from src.cli.renderers import json as json_renderer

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


# ---------------------------------------------------------------------------
# human.py: fallback branches (console = None)
# ---------------------------------------------------------------------------


def _set_console_none(monkeypatch):
    monkeypatch.setattr(human, "console", None)


def test_human_render_add_success_fallback(monkeypatch):
    """render_add_success prints fallback when console is None (line 28)."""
    _set_console_none(monkeypatch)
    human.render_add_success("test_model")


def test_human_render_list_human_fallback(monkeypatch):
    """render_list_human prints fallback when console is None (lines 55-57)."""
    _set_console_none(monkeypatch)

    class FakeModel:
        name = "model_01"
        article_name = "Art"

    human.render_list_human([FakeModel()], 1, 50, 1)


def test_human_render_view_human_fallback(monkeypatch):
    """render_view_human prints fallback when console is None (lines 62-76)."""
    _set_console_none(monkeypatch)

    class FakeArticle:
        name = "Art"
        date = "2024-01-01"

    class FakeSituation:
        name = "Sit"

    class FakeModelInfo:
        name = "model_01"
        article = FakeArticle()
        situation = FakeSituation()

        def __init__(self):
            self.compartments = []
            self.params = []

    human.render_view_human(FakeModelInfo())


def test_human_render_delete_success_fallback(monkeypatch):
    """render_delete_success prints fallback when console is None (line 84)."""
    _set_console_none(monkeypatch)
    human.render_delete_success("test_model")


def test_human_render_import_success_fallback(monkeypatch):
    """render_import_success prints fallback when console is None (lines 89-92)."""
    _set_console_none(monkeypatch)
    human.render_import_success("/path/to/file.json")


def test_human_render_export_success_fallback(monkeypatch):
    """render_export_success prints fallback when console is None (lines 97-100)."""
    _set_console_none(monkeypatch)
    human.render_export_success("/path/to/export.json", 3)


def test_human_render_human_error_fallback(monkeypatch):
    """render_human_error prints fallback when console is None (lines 105-110)."""
    _set_console_none(monkeypatch)
    human.render_human_error("ERROR_CODE", "Something failed", verbose=True)
    human.render_human_error("ERROR_CODE", "Something failed", verbose=False)


# ---------------------------------------------------------------------------
# json.py: data section (line 129)
# ---------------------------------------------------------------------------


def test_json_render_view_with_data(monkeypatch, runner):
    """render_json_view includes data section when model_info.data exists (line 129)."""
    from click.testing import CliRunner

    from src.cli.main import cli

    MODEL_JSON_WITH_DATA = (
        '{"name": "test_model_data",'
        '"situation": {"name": "sit_datasrc", "description": "D"},'
        '"article": {"name": "art_datasrc", "author": "Test Author", "date": "2024-01-01"},'
        '"data": {"name": "dat_datasource", "place": "Lab", "date": "2024-01-01", "source": "url"},'
        '"compartments": [{"name": "c_datasource", "expression": "x"}],'
        '"params": [{"name": "p_datasource", "symbol": "s", "meaning": "m"}]}'
    )

    runner = CliRunner()
    result = runner.invoke(cli, ["--format", "json", "add", "--json", MODEL_JSON_WITH_DATA])
    assert result.exit_code == 0, result.output

    result = runner.invoke(cli, ["--format", "json", "view", "test_model_data"])
    assert result.exit_code == 0, result.output
    output = json.loads(result.output)
    assert "data" in output["data"]
    assert output["data"]["data"]["name"] == "dat_datasource"


# ---------------------------------------------------------------------------
# json.py: verbose error (line 161)
# ---------------------------------------------------------------------------


def test_json_render_error_verbose():
    """render_json_error with verbose=True adds verbose key (line 161)."""
    import contextlib
    import io

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        json_renderer.render_json_error("ERR_CODE", "Something failed", verbose=True)

    output = json.loads(buf.getvalue())
    assert output["errors"]["verbose"] == "Something failed"
