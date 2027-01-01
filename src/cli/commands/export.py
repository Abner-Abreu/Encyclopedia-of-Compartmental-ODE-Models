"""Export command: export models to a JSON file."""

import json as _json
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

import click

from cli.errors import CLIError, ExportError, ValidationError
from cli.renderers.human import console, render_export_success
from cli.renderers.json import render_json_success
from cli.validators.cli_validators import validate_model_name

if TYPE_CHECKING:
    from cli.main import CliContext


@click.command("export")
@click.argument("names", nargs=-1, type=str, required=False)
@click.option(
    "--output",
    "-o",
    type=click.Path(dir_okay=False, path_type=Path),
    required=True,
    help="Output file path.",
)
@click.pass_obj
def export_cmd(obj: CliContext, names: tuple[str, ...], output: Path) -> None:
    """Export models to a JSON file.

    By default, exports all models. If NAMES are provided, exports only those models.
    Missing models are skipped with a warning.
    """
    export_models = obj.container.export_models

    # Validate and deduplicate names while preserving order
    validated_names: list[str] = []
    seen = set()
    for name in names:
        if name not in seen:
            seen.add(name)
            # Validate model name format (snake_case, 8-100 chars)
            try:
                validate_model_name(name)
            except CLIError as exc:
                raise ValidationError(
                    f"Invalid model name '{name}': {exc.message}",
                ) from exc
            validated_names.append(name)

    try:
        result = export_models.execute(validated_names if validated_names else None)
    except Exception as exc:
        raise CLIError(
            f"Failed to retrieve models for export: {exc}",
            verbose_detail=str(exc),
        ) from exc

    export_data = {
        "exported_at": datetime.now(UTC).isoformat() + "Z",
        "total_models": result.count,
        "models": [],
    }

    for info in result.models:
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
                {"name": c.compartment, "expression": c.expression} for c in info.compartments
            ],
            "params": [
                {
                    "name": p.param,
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
        ) from exc

    # Prepare output data with warnings
    output_data = {
        "file": str(output),
        "models_exported": result.count,
    }
    if result.warnings:
        output_data["warnings"] = result.warnings

    if obj.format == "json":
        render_json_success(
            command="export",
            data=output_data,
        )
    else:
        render_export_success(output, result.count)
        if result.warnings:
            if console:
                for warning in result.warnings:
                    console.print(f"[yellow]![/yellow] {warning}")
            else:
                for warning in result.warnings:
                    print(f"Warning: {warning}")


__all__ = ["export_cmd"]
