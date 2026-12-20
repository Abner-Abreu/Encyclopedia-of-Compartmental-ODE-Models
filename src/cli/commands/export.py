"""Export command: export models to a JSON file."""

from pathlib import Path
from typing import Any, Optional
from datetime import datetime, timezone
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
        model_dtos = service.to_list()
    except Exception as exc:
        raise CLIError(
            f"Failed to retrieve models for export: {exc}",
            verbose_detail=str(exc),
        )

    export_data = {
        "exported_at": datetime.now(timezone.utc).isoformat() + "Z",
        "total_models": len(model_dtos),
        "models": [],
    }

    for model_dto in model_dtos:
        # get_all returns the full ModelInfoDto with compartments and params
        try:
            info = service.get_all(model_dto.name)
        except Exception as exc:
            raise CLIError(
                f"Failed to retrieve details for model '{model_dto.name}': {exc}",
                verbose_detail=str(exc),
            )

        model_dict = {
            "name": info.name,
            "situation": {
                "name": info.situation.name,
                "description": info.situation.description,
            },
            "article": {
                "name": info.article.name,
                "author": info.article.author,
                "date": str(info.article.date),
            },
            "compartments": [
                {"name": c.name, "expression": c.expression}
                for c in info.compartments
            ],
            "params": [
                {
                    "name": p.name,
                    "linear": p.linear,
                    "symbol": p.symbol,
                    "meaning": p.meaning,
                    "min_value": p.min_value,
                    "max_value": p.max_value,
                }
                for p in info.params
            ],
        }
        if info.data:
            model_dict["data"] = {
                "name": info.data.name,
                "place": info.data.place,
                "date": str(info.data.date),
                "source": info.data.source,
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
            data={"file": str(output), "models_exported": len(model_dtos)},
        )
    else:
        render_export_success(output, len(model_dtos))


__all__ = ["export_cmd"]
