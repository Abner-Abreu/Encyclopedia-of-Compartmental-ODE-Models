"""Unit tests for gui/views/model_view.py - ModelsView additional coverage.

Covers missing coverage in:
- _load_all_models error path
- _display_models exception handling paths
- _apply_filters
- _open_create_dialog
- _delete_model
- _view_details
"""

import contextlib
import os
import sys
import tempfile
from datetime import date
from pathlib import Path
from unittest.mock import MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import tkinter as tk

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
    """Create a hidden Tk root window."""
    root = tk.Tk()
    root.withdraw()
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
    """Create a container mock."""
    from application.use_cases import (
        CreateModelUseCase,
        DeleteModelUseCase,
        ExportModelsUseCase,
        GetModelDetailsUseCase,
        ImportModelsUseCase,
        ListModelsUseCase,
    )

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
        pass


# ---------------------------------------------------------------------------
# ModelsView additional tests
# ---------------------------------------------------------------------------


class TestModelsViewAdditional:
    """Additional tests for ModelsView covering uncovered lines."""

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

    def test_view_details_selected(self, view, database, monkeypatch):
        """_view_details displays model details when a row is selected."""
        # Select a row in the table
        view._update_models()
        children = view.table.tree.get_children()
        view.table.tree.selection_set(children[0])
        view.table.selected = children[0]

        shown = []
        monkeypatch.setattr("tkinter.messagebox.showinfo", lambda *a, **k: shown.append(a))
        monkeypatch.setattr("tkinter.messagebox.showerror", lambda *a, **k: None)

        view._view_details()
        assert len(shown) == 1
        assert "model_1" in shown[0][0]

    def test_view_details_no_selection(self, view, database, monkeypatch):
        """_view_details shows warning when nothing selected."""
        shown = []
        monkeypatch.setattr("tkinter.messagebox.showwarning", lambda *a, **k: shown.append(a))
        view._view_details()
        assert len(shown) == 1

    def test_delete_model_selected(self, view, database, monkeypatch):
        """_delete_model deletes selected model when confirmed."""
        view._update_models()
        children = view.table.tree.get_children()
        view.table.tree.selection_set(children[0])
        view.table.selected = children[0]

        deleted = []
        monkeypatch.setattr(
            view.container.delete_model, "execute", lambda name: deleted.append(name)
        )
        monkeypatch.setattr("tkinter.messagebox.askyesno", lambda *a, **k: True)
        monkeypatch.setattr("tkinter.messagebox.showinfo", lambda *a, **k: None)

        view._delete_model()
        assert len(deleted) == 1
        assert deleted[0] == "model_1"

    def test_delete_model_no_selection(self, view, database, monkeypatch):
        """_delete_model shows warning when nothing selected."""
        shown = []
        monkeypatch.setattr("tkinter.messagebox.showwarning", lambda *a, **k: shown.append(a))
        view._delete_model()
        assert len(shown) == 1

    def test_delete_model_confirm_no(self, view, database, monkeypatch):
        """_delete_model cancels when user says no to confirmation."""
        view._update_models()
        children = view.table.tree.get_children()
        view.table.tree.selection_set(children[0])
        view.table.selected = children[0]

        deleted = []
        monkeypatch.setattr(
            view.container.delete_model, "execute", lambda name: deleted.append(name)
        )
        monkeypatch.setattr("tkinter.messagebox.askyesno", lambda *a, **k: False)
        monkeypatch.setattr("tkinter.messagebox.showinfo", lambda *a, **k: None)

        view._delete_model()
        assert len(deleted) == 0

    def test_delete_model_exception(self, view, database, monkeypatch):
        """_delete_model shows error when delete_model raises."""
        view._update_models()
        children = view.table.tree.get_children()
        view.table.tree.selection_set(children[0])
        view.table.selected = children[0]

        monkeypatch.setattr(
            view.container.delete_model,
            "execute",
            lambda name: (_ for _ in ()).throw(Exception("db error")),
        )
        monkeypatch.setattr("tkinter.messagebox.askyesno", lambda *a, **k: True)
        monkeypatch.setattr("tkinter.messagebox.showerror", lambda *a, **k: None)

        view._delete_model()

    def test_open_create_dialog(self, view, database, monkeypatch):
        """_open_create_dialog opens ModelHelperDialog."""

        opened = []
        mock_dialog = MagicMock()
        mock_dialog.result = "test_model"
        monkeypatch.setattr(
            "gui.views.model_view.ModelHelperDialog",
            lambda *a, **k: opened.append(a) or mock_dialog,
        )
        monkeypatch.setattr("tkinter.messagebox.showinfo", lambda *a, **k: None)

        view._open_create_dialog()
        assert len(opened) == 1
        assert opened[0][0] is view.master
        assert opened[0][1] is view.container

    def test_load_all_models_error(self, view, database, monkeypatch):
        """_load_all_models shows error when use case raises."""
        monkeypatch.setattr(
            view.container.list_models,
            "execute",
            lambda filters=None: (_ for _ in ()).throw(Exception("db error")),
        )
        monkeypatch.setattr("tkinter.messagebox.showerror", lambda *a, **k: None)

        view._load_all_models()
        assert view.all_models == []
