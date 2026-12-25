"""Import command: import models from a JSON file."""

import json as _json
from pathlib import Path
from typing import TYPE_CHECKING

import click

from cli.errors import CLIError, ImportError

if TYPE_CHECKING:
    from cli.main import CliContext


@click.command("import")
@click.argument("input_path", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Validate without persisting to database.",
)
@click.pass_obj
def import_cmd(obj: CliContext, input_path: Path, dry_run: bool) -> None:
    """Import models from a JSON file."""
    from cli.renderers.human import render_import_success
    from cli.renderers.json import render_json_success

    import_models = obj.container.import_models

    try:
        with open(input_path, encoding="utf-8") as f:
            data = _json.load(f)
    except (_json.JSONDecodeError, OSError) as exc:
        raise ImportError(
            f"Failed to read or parse JSON file: {exc}",
            verbose_detail=str(exc),
        ) from exc

    if dry_run:
        # Validate without persisting: parse structure only.
        try:
            if not isinstance(data, dict) or "models" not in data:
                raise ImportError(
                    "JSON must contain 'models' key.",
                    verbose_detail="Missing 'models' key in import file.",
                )
            for i, model_data in enumerate(data["models"]):
                if not isinstance(model_data, dict):
                    raise ImportError(
                        f"models[{i}] must be an object.",
                        verbose_detail=f"Found {type(model_data).__name__}.",
                    )
                if not model_data.get("name", "").strip():
                    raise ImportError(
                        f"models[{i}].name is required.",
                        verbose_detail=f"Missing name in models[{i}].",
                    )
        except ImportError:
            raise
        except Exception as exc:
            raise ImportError(
                f"Import validation failed: {exc}",
                verbose_detail=str(exc),
            ) from exc
        if obj.format == "json":
            render_json_success(
                command="import",
                data={"file": str(input_path), "status": "validated", "dry_run": True},
            )
        else:
            click.echo(f"[DRY-RUN] Import validated successfully for '{input_path}'.")
        return

    result = import_models.execute(data)

    if result.total == 0:
        raise CLIError(
            "Import file contains no models to import.",
            error_code="NO_MODELS",
        )

    if not result.success:
        # Nothing was inserted — all models were duplicates or invalid.
        raise CLIError(
            f"Import failed: {result.duplicated} duplicated, "
            f"{result.invalid} invalid out of {result.total} total model(s).",
            error_code="IMPORT_FAILED",
        )

    status = "imported" if result.inserted == result.total else "partial"

    if obj.format == "json":
        render_json_success(
            command="import",
            data={
                "file": str(input_path),
                "status": status,
                "inserted": result.inserted,
                "duplicated": result.duplicated,
                "invalid": result.invalid,
                "total": result.total,
            },
        )
    else:
        if result.inserted == result.total:
            render_import_success(input_path)
        else:
            click.echo(
                f"Imported {result.inserted} of {result.total} model(s) from "
                f"'{input_path}' ({result.duplicated} duplicated, "
                f"{result.invalid} invalid)."
            )


__all__ = ["import_cmd"]
