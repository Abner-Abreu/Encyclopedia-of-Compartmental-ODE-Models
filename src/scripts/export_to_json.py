"""Export models to a JSON file (standalone script)."""

import json
import logging
import sys
from datetime import date, datetime
from pathlib import Path

src_path = Path(__file__).parent.parent
sys.path.insert(0, str(src_path))

from application.use_cases.export_models import ExportModelsUseCase  # noqa: E402
from database import db  # noqa: E402
from infrastructure.database.unit_of_work import SqliteUnitOfWork  # noqa: E402

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def _build_uow() -> SqliteUnitOfWork:
    """Build a Unit of Work bound to the shared application database."""
    return SqliteUnitOfWork(db)


def export_all_models(output_path: str) -> bool:
    """Export all models to a JSON file."""
    uow = _build_uow()
    exporter = ExportModelsUseCase(uow)

    model_infos = exporter.execute()

    if not model_infos:
        logger.warning("No models found in database")
        return False

    result = {
        "exported_at": datetime.now().isoformat(),
        "total_models": len(model_infos),
        "models": [],
    }

    for info in model_infos:
        model_dict = {
            "name": info.name,
            "situation": {
                "name": info.situation.name,
                "description": info.situation.description,
            }
            if info.situation
            else None,
            "article": {
                "name": info.article.name,
                "author": info.article.author,
                "date": _format_date(info.article.date),
            }
            if info.article
            else None,
            "data": {
                "name": info.data.name,
                "place": info.data.place,
                "date": _format_date(info.data.date),
                "source": info.data.source,
            }
            if info.data
            else None,
            "compartments": [
                {"name": c.compartment, "expression": c.expression} for c in info.compartments
            ],
            "params": [
                {
                    "name": p.param,
                    "linear": p.linear,
                    "symbol": p.symbol,
                    "meaning": p.meaning,
                }
                for p in info.params
            ],
        }
        result["models"].append(model_dict)
        logger.info(f"✅ Exported model: {info.name}")

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    logger.info(f"📊 Export complete: {len(result['models'])} models exported to {output_path}")
    return True


def _format_date(date_value) -> str:
    """Convert a date to an ISO string (YYYY-MM-DD)."""
    if date_value is None:
        return None
    if isinstance(date_value, (date, datetime)):
        return date_value.isoformat()
    return str(date_value)


def main():
    if len(sys.argv) < 2:
        print("Usage: python src/scripts/export_to_json.py <output_path>")
        print("\nExample:")
        print("  python src/scripts/export_to_json.py data/export.json")
        sys.exit(1)

    output_path = sys.argv[1]

    # Add extension if not given
    path = Path(output_path)
    if path.suffix == "":
        output_path = str(path.with_suffix(".json"))

    from database import init_db

    init_db()

    success = export_all_models(output_path)

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
