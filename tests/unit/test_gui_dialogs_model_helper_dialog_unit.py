"""Unit tests for gui/dialogs/model_helper_dialog.py - ModelHelperDialog.

Covers missing coverage in:
- __init__ and _create_window (widget creation)
- _continue (valid input, invalid input/error path)
"""

import contextlib
import os
import sys
import tempfile
import tkinter as tk
from pathlib import Path

import pytest

# Ensure src/ is importable.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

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
    """Temporary SQLite database."""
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
    from infrastructure.database.unit_of_work import SqliteUnitOfWork

    uow = SqliteUnitOfWork(database)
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


# ---------------------------------------------------------------------------
# ModelHelperDialog tests
# ---------------------------------------------------------------------------


class TestModelHelperDialog:
    """Tests for gui/dialogs/model_helper_dialog.py ModelHelperDialog."""

    def test_init(self, root, container):
        """Dialog initializes with entry fields."""
        from gui.dialogs.model_helper_dialog import ModelHelperDialog

        dlg = ModelHelperDialog(root, container)
        assert dlg.master is root
        assert dlg.container is container
        assert dlg.result is None
        assert dlg.entry_compartments is not None
        assert dlg.entry_params is not None
        assert dlg.btn_save is not None
        dlg.window.destroy()

    def test_continue_valid(self, root, container, monkeypatch):
        """_continue with valid integers opens ModelDialog and closes helper."""
        from gui.dialogs.model_helper_dialog import ModelHelperDialog

        dlg = ModelHelperDialog(root, container)
        dlg.entry_compartments.insert(0, "2")
        dlg.entry_params.insert(0, "3")

        created = []
        monkeypatch.setattr(
            "gui.dialogs.model_helper_dialog.ModelDialog",
            lambda *args, **kwargs: created.append(args),
        )
        monkeypatch.setattr("tkinter.messagebox.showerror", lambda *a, **k: None)

        dlg._continue()

        assert len(created) == 1
        assert created[0][1] is container
        assert created[0][2] == 2
        assert created[0][3] == 3
        assert not dlg.window.winfo_exists()

    def test_continue_invalid(self, root, container, monkeypatch):
        """_continue with non-integer input shows error and stays open."""
        from gui.dialogs.model_helper_dialog import ModelHelperDialog

        dlg = ModelHelperDialog(root, container)
        dlg.entry_compartments.insert(0, "abc")
        dlg.entry_params.insert(0, "xyz")

        shown = []
        monkeypatch.setattr("tkinter.messagebox.showerror", lambda *a, **k: shown.append(a))
        monkeypatch.setattr(
            "gui.dialogs.model_helper_dialog.ModelHelperDialog", lambda *a, **k: None
        )

        dlg._continue()

        assert len(shown) == 1
        assert "Validation Error" in shown[0][0]
        assert dlg.window.winfo_exists()

    def test_continue_empty(self, root, container, monkeypatch):
        """_continue with empty input shows error."""
        from gui.dialogs.model_helper_dialog import ModelHelperDialog

        dlg = ModelHelperDialog(root, container)

        shown = []
        monkeypatch.setattr("tkinter.messagebox.showerror", lambda *a, **k: shown.append(a))
        monkeypatch.setattr(
            "gui.dialogs.model_helper_dialog.ModelHelperDialog", lambda *a, **k: None
        )

        dlg._continue()
        assert len(shown) == 1
        assert dlg.window.winfo_exists()
