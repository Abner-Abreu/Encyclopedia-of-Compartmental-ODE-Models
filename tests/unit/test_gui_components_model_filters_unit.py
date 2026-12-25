"""Unit tests for gui/components/model_filters.py - ModelFilters.

Covers missing coverage in:
- __init__ and _create_widgets (widget creation)
- _apply_filters (calls callback with filters)
- _clear_filters (clears all entry fields)
- _show_all (clears filters and applies)
- _get_filters (collects values into ModelFilters)
"""

import sys
import tkinter as tk
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import pytest

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session")
def root():
    """Create a hidden Tk root window for GUI tests."""
    root = tk.Tk()
    root.withdraw()
    yield root
    root.destroy()


# ---------------------------------------------------------------------------
# ModelFilters tests
# ---------------------------------------------------------------------------


class TestModelFilters:
    """Tests for gui/components/model_filters.py ModelFilters."""

    def test_init(self, root):
        """ModelFilters initializes with all widgets."""
        from gui.components.model_filters import ModelFilters

        called = []
        filters = ModelFilters(root, on_filter=lambda f: called.append(f))
        assert filters.master is root
        assert filters.on_filter is not None
        assert filters.on_clear is None
        assert filters.frame is not None
        assert filters.entry_name is not None
        assert filters.entry_parameter is not None
        assert filters.entry_compartment is not None
        assert filters.entry_situation is not None
        assert filters.entry_article is not None
        assert filters.var_linear is not None
        assert filters.var_linear.get() is False

    def test_init_with_on_clear(self, root):
        """ModelFilters with on_clear callback."""
        from gui.components.model_filters import ModelFilters

        on_clear_called = []
        filters = ModelFilters(
            root, on_filter=lambda f: None, on_clear=lambda: on_clear_called.append(True)
        )
        assert filters.on_clear is not None

    def test_get_filters(self, root):
        """_get_filters collects all filter values."""
        from gui.components.model_filters import ModelFilters

        filters = ModelFilters(root, on_filter=lambda f: None)
        filters.entry_name.insert(0, "test_model")
        filters.entry_parameter.insert(0, "param_1")
        filters.entry_compartment.insert(0, "comp_1")
        filters.entry_situation.insert(0, "sit_1")
        filters.entry_article.insert(0, "art_1")
        filters.var_linear.set(True)

        result = filters._get_filters()
        assert result.name_contains == "test_model"
        assert result.parameter_contains == "param_1"
        assert result.compartment_contains == "comp_1"
        assert result.situation_contains == "sit_1"
        assert result.article_contains == "art_1"
        assert result.all_linear is True

    def test_get_filters_empty(self, root):
        """_get_filters returns empty strings when nothing entered."""
        from gui.components.model_filters import ModelFilters

        filters = ModelFilters(root, on_filter=lambda f: None)
        result = filters._get_filters()
        assert result.name_contains == ""
        assert result.parameter_contains == ""
        assert result.compartment_contains == ""
        assert result.situation_contains == ""
        assert result.article_contains == ""
        assert result.all_linear is False

    def test_apply_filters_calls_callback(self, root):
        """_apply_filters calls on_filter with current values."""
        from gui.components.model_filters import ModelFilters

        called = []
        filters = ModelFilters(root, on_filter=lambda f: called.append(f))
        filters.entry_name.insert(0, "test_model")
        filters._apply_filters()
        assert len(called) == 1
        assert called[0].name_contains == "test_model"

    def test_clear_filters(self, root):
        """_clear_filters clears all entry fields."""
        from gui.components.model_filters import ModelFilters

        filters = ModelFilters(root, on_filter=lambda f: None)
        filters.entry_name.insert(0, "test_model")
        filters.entry_parameter.insert(0, "param_1")
        filters.entry_compartment.insert(0, "comp_1")
        filters.entry_situation.insert(0, "sit_1")
        filters.entry_article.insert(0, "art_1")

        filters._clear_filters()
        assert filters.entry_name.get() == ""
        assert filters.entry_parameter.get() == ""
        assert filters.entry_compartment.get() == ""
        assert filters.entry_situation.get() == ""
        assert filters.entry_article.get() == ""

    def test_show_all(self, root):
        """_show_all clears filters and applies empty filters."""
        from gui.components.model_filters import ModelFilters

        called = []
        filters = ModelFilters(root, on_filter=lambda f: called.append(f))
        filters.entry_name.insert(0, "test_model")
        filters.var_linear.set(True)

        filters._show_all()
        assert filters.entry_name.get() == ""
        assert filters.var_linear.get() is True
        assert len(called) == 1
        assert called[0].name_contains == ""
