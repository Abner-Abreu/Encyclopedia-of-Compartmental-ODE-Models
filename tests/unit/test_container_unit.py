"""Unit tests for container.py - composition root.

Covers missing coverage in:
- build_container with existing proxy database (reuse path)
- build_container creating a new database (creation path)
"""

import sys
from pathlib import Path
from unittest.mock import MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))


class TestContainer:
    def test_build_container_reuses_existing_proxy(self, monkeypatch):
        """build_container reuses an already-initialized proxy database."""
        from container import build_container
        from infrastructure.database.tables import database_proxy

        mock_db = MagicMock()
        mock_db.is_closed.return_value = False
        database_proxy.obj = mock_db  # type: ignore[attr-defined]

        try:
            container = build_container()
            assert container is not None
            assert hasattr(container, "create_model")
            assert hasattr(container, "list_models")
            assert hasattr(container, "get_model_details")
            assert hasattr(container, "delete_model")
            assert hasattr(container, "import_models")
            assert hasattr(container, "export_models")
        finally:
            database_proxy.obj = None  # type: ignore[attr-defined]

    def test_build_container_creates_new_database(self, monkeypatch, tmp_path):
        """build_container creates a new database when proxy is empty."""
        from container import build_container
        from infrastructure.database.tables import database_proxy

        database_proxy.obj = None  # type: ignore[attr-defined]

        try:
            db_path = str(tmp_path / "test_container.db")
            container = build_container(db_path=db_path)
            assert container is not None
            assert hasattr(container, "create_model")
            assert hasattr(container, "list_models")
        finally:
            db = database_proxy.obj  # type: ignore[attr-defined]
            database_proxy.obj = None  # type: ignore[attr-defined]
            if db is not None and not db.is_closed():
                db.close()
