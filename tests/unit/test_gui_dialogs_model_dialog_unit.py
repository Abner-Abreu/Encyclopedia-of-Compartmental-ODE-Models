"""Unit tests for gui/dialogs/model_dialog.py - ModelDialog.

Covers missing coverage in:
- __init__ with various compartments_cant/params_cant
- _create_window (widget creation)
- _create_compartment_entries / _create_parameter_entries
- _get_compartment_data / _get_parameter_data
- _save (success, ValueError, Exception paths)
- _cancel
- _generate_model_info (with all fields filled)
"""

import contextlib
import os
import sys
import tempfile
import tkinter as tk
from datetime import date
from pathlib import Path

import pytest

# Ensure src/ is importable.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from application.dtos import (
    ArticleDto,
    ModelInfoDto,
    SituationDto,
)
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
# ModelDialog tests
# ---------------------------------------------------------------------------


class TestModelDialog:
    """Tests for gui/dialogs/model_dialog.py ModelDialog."""

    @pytest.fixture
    def dialog(self, root, container, database):
        """Create a ModelDialog with pre-populated data."""
        from gui.dialogs.model_dialog import ModelDialog

        # Prerequisite data
        Article.create(name="art_1", author="Author", date=date(2024, 1, 1))
        Situation.create(name="sit_1", description="desc")
        Model.create(name="model_1", article="art_1", situation="sit_1", data=None)
        Compartment.create(name="comp_1")
        Param.create(name="param_1")

        dlg = ModelDialog(root, container, compartments_cant=1, params_cant=1)
        yield dlg
        with contextlib.suppress(tk.TclError):
            dlg.window.destroy()

    def test_init_defaults(self, root, container):
        """Dialog initializes with default compartments_cant=1, params_cant=1."""
        from gui.dialogs.model_dialog import ModelDialog

        dlg = ModelDialog(root, container)
        assert dlg.master is root
        assert dlg.container is container
        assert dlg.result is None
        assert dlg.compartments_cant == 1
        assert dlg.params_cant == 1
        assert len(dlg.compartments_entries) == 1
        assert len(dlg.parameters_entries) == 1
        dlg.window.destroy()

    def test_init_custom_counts(self, root, container):
        """Dialog initializes with custom compartment/param counts."""
        from gui.dialogs.model_dialog import ModelDialog

        dlg = ModelDialog(root, container, compartments_cant=3, params_cant=2)
        assert dlg.compartments_cant == 3
        assert dlg.params_cant == 2
        assert len(dlg.compartments_entries) == 3
        assert len(dlg.parameters_entries) == 2
        dlg.window.destroy()

    def test_get_compartment_data(self, dialog):
        """_get_compartment_data collects compartment entries."""
        dialog.compartments_entries[0]["name"].insert(0, "comp_alpha")
        dialog.compartments_entries[0]["expression"].insert(0, "dA/dt")

        result = dialog._get_compartment_data()
        assert len(result) == 1
        assert result[0].name == "comp_alpha"
        assert result[0].expression == "dA/dt"

    def test_get_parameter_data(self, dialog):
        """_get_parameter_data collects parameter entries."""
        dialog.parameters_entries[0]["name"].insert(0, "param_alpha")
        dialog.parameters_entries[0]["symbol"].insert(0, "k")
        dialog.parameters_entries[0]["meaning"].insert(0, "rate constant")
        dialog.parameters_entries[0]["linear"].set(True)

        result = dialog._get_parameter_data()
        assert len(result) == 1
        assert result[0].name == "param_alpha"
        assert result[0].symbol == "k"
        assert result[0].meaning == "rate constant"
        assert result[0].linear is True

    def test_generate_model_info(self, dialog):
        """_generate_model_info builds a complete ModelInfoDto."""
        dialog.entry_name.insert(0, "test_model")
        dialog.entry_situation_name.insert(0, "sit_1")
        dialog.entry_situation_description.insert(0, "test situation")
        dialog.entry_article_name.insert(0, "art_1")
        dialog.entry_article_author.insert(0, "Author")
        dialog.entry_article_date.insert(0, "2024-01-01")
        dialog.entry_data_name.insert(0, "dat_1")
        dialog.entry_data_place.insert(0, "Lab")
        dialog.entry_data_date.insert(0, "2024-01-01")
        dialog.entry_data_source.insert(0, "url")

        dialog.compartments_entries[0]["name"].insert(0, "comp_1")
        dialog.compartments_entries[0]["expression"].insert(0, "dC/dt")

        dialog.parameters_entries[0]["name"].insert(0, "param_1")
        dialog.parameters_entries[0]["symbol"].insert(0, "k")
        dialog.parameters_entries[0]["meaning"].insert(0, "rate")
        dialog.parameters_entries[0]["linear"].set(True)

        info = dialog._generate_model_info()
        assert isinstance(info, ModelInfoDto)
        assert info.name == "test_model"
        assert info.situation.name == "sit_1"
        assert info.situation.description == "test situation"
        assert info.article.name == "art_1"
        assert info.article.author == "Author"
        assert info.article.date == date(2024, 1, 1)
        assert info.data.name == "dat_1"
        assert info.data.place == "Lab"
        assert info.data.source == "url"
        assert len(info.compartments) == 1
        assert info.compartments[0].name == "comp_1"
        assert info.compartments[0].expression == "dC/dt"
        assert len(info.params) == 1
        assert info.params[0].name == "param_1"
        assert info.params[0].linear is True

    def test_save_success(self, dialog, monkeypatch):
        """_save creates model and closes dialog."""
        dialog.entry_name.insert(0, "test_model")
        dialog.entry_situation_name.insert(0, "sit_1")
        dialog.entry_article_name.insert(0, "art_1")
        dialog.entry_article_author.insert(0, "Author")
        dialog.entry_article_date.insert(0, "2024-01-01")

        created = []
        monkeypatch.setattr(
            dialog.container.create_model, "execute", lambda dto: created.append(dto)
        )
        monkeypatch.setattr("tkinter.messagebox.showerror", lambda *a, **k: None)

        # Mock _generate_model_info to return a valid DTO
        dialog._generate_model_info = lambda: ModelInfoDto(
            name="test_model",
            compartments=[],
            params=[],
            situation=SituationDto(name="sit_1", description="desc"),
            article=ArticleDto(name="art_1", author="Author", date=date(2024, 1, 1)),
            data=None,
        )

        dialog._save()
        assert len(created) == 1
        assert not dialog.window.winfo_exists()

    def test_save_validation_error(self, dialog, monkeypatch):
        """_save shows error when validation fails."""
        dialog.entry_name.insert(0, "")

        monkeypatch.setattr("tkinter.messagebox.showerror", lambda *a, **k: None)
        dialog._save()
        assert dialog.window.winfo_exists()
        assert dialog.result is None

    def test_save_exception(self, dialog, monkeypatch):
        """_save shows error when create_model raises."""
        dialog.entry_name.insert(0, "test_model")
        dialog.entry_situation_name.insert(0, "sit_1")
        dialog.entry_article_name.insert(0, "art_1")
        dialog.entry_article_author.insert(0, "Author")
        dialog.entry_article_date.insert(0, "2024-01-01")

        monkeypatch.setattr(
            dialog.container.create_model,
            "execute",
            lambda dto: (_ for _ in ()).throw(Exception("db error")),
        )
        monkeypatch.setattr("tkinter.messagebox.showerror", lambda *a, **k: None)

        dialog._save()
        assert dialog.result is None
        assert dialog.window.winfo_exists()

    def test_cancel(self, dialog):
        """_cancel closes dialog without setting result."""
        dialog._cancel()
        assert dialog.result is None
        assert not dialog.window.winfo_exists()
