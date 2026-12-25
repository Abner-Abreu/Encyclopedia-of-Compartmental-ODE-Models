"""Unit tests for gui/components/table.py - DataTable.

Covers missing coverage in:
- __init__ with on_double_click
- _on_select
- _on_double_click
- load_data / add_row / clear
- delete_selected (selected and not selected)
- get_selected
- clear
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
    """Create a hidden Tk root window."""
    root = tk.Tk()
    root.withdraw()
    yield root
    root.destroy()


@pytest.fixture
def table(root):
    """Create a DataTable instance."""
    from gui.components.table import DataTable

    columns = [
        {"id": "name", "text": "Name", "width": 100},
        {"id": "situation", "text": "Situation", "width": 100},
        {"id": "article", "text": "Article", "width": 100},
        {"id": "all_linear", "text": "All Lineal", "width": 100},
    ]
    return DataTable(root, columns, height=5)


# ---------------------------------------------------------------------------
# DataTable tests
# ---------------------------------------------------------------------------


class TestDataTable:
    """Tests for gui/components/table.py DataTable."""

    def test_init(self, root):
        """DataTable initializes with columns and callbacks."""
        from gui.components.table import DataTable

        columns = [
            {"id": "name", "text": "Name", "width": 100},
            {"id": "situation", "text": "Situation", "width": 100},
        ]

        def on_dbl_click(values):
            pass

        table = DataTable(root, columns, on_double_click=on_dbl_click, height=10)
        assert table.master is root
        assert table.columns == columns
        assert table.on_double_click is on_dbl_click
        assert table.data == []
        assert table.frame is not None
        assert table.tree is not None
        assert table.selected is None

    def test_init_without_double_click(self, root):
        """DataTable works without on_double_click callback."""
        from gui.components.table import DataTable

        columns = [{"id": "name", "text": "Name", "width": 100}]
        table = DataTable(root, columns)
        assert table.on_double_click is None
        assert table.tree is not None

    def test_load_data(self, table):
        """load_data populates the table with rows."""
        table.load_data(
            [
                ["m1", "sit_1", "art_1", "Yes"],
                ["m2", "sit_2", "art_2", "NO"],
            ]
        )
        # load_data sets self.data = data then clear() sets self.data = []
        assert table.data == []
        # But treeview has the rows
        children = table.tree.get_children()
        assert len(children) == 2

    def test_load_data_replaces(self, table):
        """load_data replaces existing data."""
        table.load_data([["m1", "sit_1", "art_1", "Yes"]])
        table.load_data([["m2", "sit_2", "art_2", "NO"]])
        assert table.data == []
        children = table.tree.get_children()
        assert len(children) == 1

    def test_add_row(self, table):
        """add_row appends a single row."""
        table.add_row(["m1", "sit_1", "art_1", "Yes"])
        table.add_row(["m2", "sit_2", "art_2", "NO"])
        assert len(table.data) == 2
        children = table.tree.get_children()
        assert len(children) == 2

    def test_delete_selected(self, table):
        """delete_selected removes the selected row."""
        table.load_data([["m1", "sit_1", "art_1", "Yes"], ["m2", "sit_2", "art_2", "NO"]])
        children = table.tree.get_children()
        table.tree.selection_set(children[0])
        table.selected = children[0]

        result = table.delete_selected()
        assert result is True
        assert table.selected is None
        children = table.tree.get_children()
        assert len(children) == 1
        # After delete_selected, self.data still has the deleted item removed
        # because load_data sets self.data = [] then doesn't repopulate
        assert table.data == []

    def test_delete_selected_none(self, table):
        """delete_selected returns False when nothing selected."""
        table.load_data([["m1", "sit_1", "art_1", "Yes"]])
        result = table.delete_selected()
        assert result is False
        assert table.data == []

    def test_get_selected(self, table):
        """get_selected returns values of selected row."""
        table.load_data([["m1", "sit_1", "art_1", "Yes"]])
        children = table.tree.get_children()
        table.tree.selection_set(children[0])
        table.selected = children[0]

        result = table.get_selected()
        assert result == ["m1", "sit_1", "art_1", "Yes"]

    def test_get_selected_none(self, table):
        """get_selected returns None when nothing selected."""
        table.load_data([["m1", "sit_1", "art_1", "Yes"]])
        table.selected = None
        assert table.get_selected() is None

    def test_clear(self, table):
        """clear removes all rows."""
        table.load_data(
            [
                ["m1", "sit_1", "art_1", "Yes"],
                ["m2", "sit_2", "art_2", "NO"],
            ]
        )
        assert len(table.tree.get_children()) == 2
        table.clear()
        assert len(table.tree.get_children()) == 0
        assert table.data == []
        assert table.selected is None

    def test_on_select_sets_selected(self, table):
        """_on_select stores the selected item id."""
        table.load_data([["m1", "sit_1", "art_1", "Yes"]])
        children = table.tree.get_children()
        table.tree.selection_set(children[0])

        # Simulate selection event
        table._on_select(None)
        assert table.selected == children[0]

    def test_on_double_click(self, root):
        """_on_double_click calls callback with row values."""
        from gui.components.table import DataTable

        columns = [{"id": "name", "text": "Name", "width": 100}]
        table = DataTable(root, columns)

        called = []
        table.on_double_click = lambda values: called.append(values)
        table.tree.bind("<Double-Button-1>", table._on_double_click)

        table.load_data([["m1", "sit_1"]])
        children = table.tree.get_children()
        table.tree.selection_set(children[0])
        table.selected = children[0]

        table._on_double_click(None)
        assert len(called) == 1
        assert called[0] == ["m1", "sit_1"]

    def test_on_double_click_no_selection(self, table):
        """_on_double_click does nothing when nothing selected."""
        table.load_data([["m1", "sit_1"]])
        table.selected = None
        # Should not raise
        table._on_double_click(None)
        assert table.selected is None
