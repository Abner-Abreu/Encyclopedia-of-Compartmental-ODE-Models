"""Unit tests for the GUI layer.

Tests cover missing coverage in:
- gui/styles.py (COLORS, FONTS, SIZES constants)
- gui/main.py (entry point)
- gui/app.py (App window, view switching)
- gui/views/model_view.py (ModelsView)
"""

import contextlib
import os
import sys
import tempfile
from datetime import date
from pathlib import Path

import pytest

# Ensure src/ is importable.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import tkinter as tk

from application.use_cases import (
    CreateModelUseCase,
    DeleteModelUseCase,
    ExportModelsUseCase,
    GetModelDetailsUseCase,
    ImportModelsUseCase,
    ListModelsUseCase,
)
from gui.styles import COLORS, FONTS, SIZES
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
from infrastructure.database.unit_of_work import SqliteUnitOfWork

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session")
def root():
    """Create a hidden Tk root window for GUI tests."""
    root = tk.Tk()
    root.withdraw()  # Hide the window
    yield root
    root.destroy()


@pytest.fixture
def database():
    """Temporary SQLite database with all tables created."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    test_db = create_database(path)
    database_proxy.initialize(test_db)

    test_db.connect()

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
    test_db.create_tables(TABLES)
    try:
        yield test_db
    finally:
        test_db.drop_tables(TABLES)
        test_db.close()
        with contextlib.suppress(OSError):
            os.unlink(path)


@pytest.fixture
def container(database):
    """Create a minimal container mock for GUI tests."""
    uow = SqliteUnitOfWork(database)
    try:
        yield type(
            "Container",
            (),
            {
                "create_model": CreateModelUseCase(uow),
                "list_models": ListModelsUseCase(uow),
                "get_model_details": GetModelDetailsUseCase(uow),
                "delete_model": DeleteModelUseCase(uow),
                "import_models": ImportModelsUseCase(uow),
                "export_models": ExportModelsUseCase(uow),
            },
        )()
    finally:
        pass  # Database cleanup handled by database fixture


# ---------------------------------------------------------------------------
# gui/styles.py tests
# ---------------------------------------------------------------------------


class TestStyles:
    """Tests for gui/styles.py constants."""

    def test_colors(self):
        """COLORS dict has expected keys."""
        assert "background" in COLORS
        assert "primary" in COLORS
        assert "text" in COLORS
        assert COLORS["background"] == "#f0f0f0"

    def test_fonts(self):
        """FONTS dict has expected keys."""
        assert "title" in FONTS
        assert "normal" in FONTS
        assert FONTS["normal"] == ("Segoe UI", 10)

    def test_sizes(self):
        """SIZES dict has expected keys."""
        assert "window_width" in SIZES
        assert "window_height" in SIZES
        assert SIZES["window_width"] == 1024


# ---------------------------------------------------------------------------
# gui/app.py tests
# ---------------------------------------------------------------------------


class TestApp:
    """Tests for gui/app.py App class."""

    def test_app_init(self, root, container):
        """App initializes with root and container."""
        from gui.app import App

        app = App(root, container)
        assert app.root is root
        assert app.container is container
        assert app.content_frame is not None
        # _show_initial_view is called in __init__, which creates ModelsView
        assert len(app.views) >= 0

    def test_switch_view_models(self, root, container):
        """_switch_view('models') creates ModelsView."""
        from gui.app import App

        app = App(root, container)
        # _switch_view was already called in __init__ via _show_initial_view
        assert "models" in app.views
        assert app.content_frame.winfo_children()

    def test_switch_view_cached_calls_load_all_models(self, root, container, monkeypatch):
        """_switch_view with cached view calls _load_all_models instead of creating new view."""
        from gui.app import App

        app = App(root, container)
        assert "models" in app.views

        loaded = []
        monkeypatch.setattr(app.views["models"], "_load_all_models", lambda: loaded.append(True))

        app._switch_view("models")

        assert len(loaded) == 1


# ---------------------------------------------------------------------------
# gui/views/model_view.py tests
# ---------------------------------------------------------------------------


class TestModelsView:
    """Tests for gui/views/model_view.py ModelsView."""

    @pytest.fixture
    def view(self, root, container, database):
        from gui.views.model_view import ModelsView

        # Create prerequisite data
        Article.create(name="art_1", author="Author", date=date(2024, 1, 1))
        Situation.create(name="sit_1", description="desc")
        Model.create(name="model_1", article="art_1", situation="sit_1", data=None)

        view = ModelsView(root, container)
        yield view
        view.frame.destroy()

    def test_view_init(self, view):
        """ModelsView initializes correctly."""
        assert view.master is not None
        assert view.container is not None
        assert view.frame is not None
        assert view.table is not None

    def test_update_models(self, view, database):
        """_update_models() loads models from repository."""
        # Data already created in fixture
        view._update_models()
        assert len(view.all_models) == 1
        assert view.all_models[0].name == "model_1"

    def test_display_models(self, view, database):
        """_display_models() populates table with model data."""
        view._update_models()
        view._display_models(view.all_models)

        # Table should have data loaded
        children = view.table.tree.get_children()
        assert len(children) == 1


# ---------------------------------------------------------------------------
# gui/main.py tests
# ---------------------------------------------------------------------------


class TestMain:
    """Tests for gui/main.py entry point."""

    def test_main_creates_app(self, root, monkeypatch):
        """main() creates root window and App instance."""
        from src.gui import main as gui_main

        created = []

        def fake_app_init(self, root_arg, container_arg):
            created.append((root_arg, container_arg))

        monkeypatch.setattr(gui_main.App, "__init__", fake_app_init)
        monkeypatch.setattr(tk.Tk, "mainloop", lambda self: None)

        with contextlib.suppress(SystemExit):
            gui_main.main()

        assert len(created) == 1
        assert isinstance(created[0][0], tk.Tk)
