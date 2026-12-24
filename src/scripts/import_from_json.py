"""Import models from a JSON file (standalone script)."""

import json
import logging
import sys
from pathlib import Path

src_path = Path(__file__).parent.parent
sys.path.insert(0, str(src_path))

from application.use_cases.import_models import ImportModelsUseCase  # noqa: E402
from database import db  # noqa: E402
from infrastructure.database.unit_of_work import SqliteUnitOfWork  # noqa: E402

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def _build_uow() -> SqliteUnitOfWork:
    """Build a Unit of Work bound to the shared application database."""
    return SqliteUnitOfWork(db)


def import_from_file(filepath: str) -> bool:
    """Imports data from JSON file."""
    uow = _build_uow()
    importer = ImportModelsUseCase(uow)

    path = Path(filepath)
    if not path.exists():
        logger.error(f"File not found: {filepath}")
        return False

    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    return importer.execute(data)


def main():
    if len(sys.argv) < 2:
        print("Usage: python import_from_json.py <path_to_json>")
        sys.exit(1)

    from database import init_db

    init_db()

    filepath = sys.argv[1]
    success = import_from_file(filepath)

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
