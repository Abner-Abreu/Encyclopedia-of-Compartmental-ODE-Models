"""Export command: export models to a JSON file."""

from pathlib import Path
from typing import Any, Optional
from datetime import datetime
import json as _json

import click

from src.cli.errors import CLIError, ExportError


@click.command("export")
@click.option(
    "--output",
    "-o",
    type=click.Path(dir_okay=False, path_type=Path),
    required=True,
    help="Output file path.",
)
@click.pass_obj
def export_cmd(obj: Any, output: Path) -> None:
    """Export all models to a JSON file."""
    from src.services import ServiceHandler
    from src.cli.renderers.human import render_export_success
    from src.cli.renderers.json import render_json_success

    service = ServiceHandler()

    try:
        models = service.to_list()
    except Exception as exc:
        raise CLIError(
            f"Failed to retrieve models for export: {exc}",
            verbose_detail=str(exc),
        )

    export_data = {
        "exported_at": datetime.utcnow().isoformat() + "Z",
        "total_models": len(models),
        "models": [],
    }

    for model_dto in models:
        model_dict = {
            "name": model_dto.name,
            "situation": {
                "name": model_dto.situation.name,
                "description": model_dto.situation.description,
            },
            "article": {
                "name": model_dto.article.name,
                "author": model_dto.article.author,
                "date": str(model_dto.article.date),
            },
            "compartments": [
                {"name": c.name, "expression": c.expression}
                for c in model_dto.compartments
            ],
            "params": [
                {
                    "name": p.name,
                    "linear": p.linear,
                    "symbol": p.symbol,
                    "meaning": p.meaning,
                }
                for p in model_dto.params
            ],
        }
        if model_dto.data:
            model_dict["data"] = {
                "name": model_dto.data.name,
                "place": model_dto.data.place,
                "date": str(model_dto.data.date),
                "source": model_dto.data.source,
            }
        export_data["models"].append(model_dict)

    try:
        with open(output, "w", encoding="utf-8") as f:
            _json.dump(export_data, f, indent=2, ensure_ascii=False)
    except OSError as exc:
        raise ExportError(
            f"Failed to write export file: {exc}",
            verbose_detail=str(exc),
        )

    if obj.format == "json":
        render_json_success(
            command="export",
            data={"file": str(output), "models_exported": len(models)},
        )
    else:
        render_export_success(output, len(models))


__all__ = ["export_cmd"]
