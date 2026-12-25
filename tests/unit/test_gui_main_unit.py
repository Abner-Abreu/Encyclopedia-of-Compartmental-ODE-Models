"""Unit tests for gui/main.py - main entry point.

Covers missing coverage in:
- main() function (build_container, tk.Tk, App, mainloop)
"""

import contextlib
import sys
from pathlib import Path
from unittest.mock import MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import tkinter as tk


class TestMain:
    def test_main_creates_app_and_runs_mainloop(self, monkeypatch):
        """main() builds container, creates App, and starts mainloop."""
        from src.gui import main as gui_main

        built = []
        created_app = []
        mainloop_called = []

        def fake_build_container():
            built.append(True)
            return MagicMock()

        fake_root = MagicMock()
        fake_root.mainloop = lambda: mainloop_called.append(True)

        def fake_tk():
            return fake_root

        def fake_app_init(self, root_arg, container_arg):
            created_app.append((root_arg, container_arg))

        monkeypatch.setattr(gui_main, "build_container", fake_build_container)
        monkeypatch.setattr(tk, "Tk", fake_tk)
        monkeypatch.setattr(gui_main.App, "__init__", fake_app_init)

        with contextlib.suppress(SystemExit):
            gui_main.main()

        assert len(built) == 1
        assert len(created_app) == 1
        assert created_app[0][0] is fake_root
        assert isinstance(created_app[0][1], MagicMock)
        assert len(mainloop_called) == 1
