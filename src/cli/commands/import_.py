"""Import command: import models from a JSON file."""

import json as _json
from pathlib import Path
from typing import Any

import click

from application.use_cases.import_models import ImportModelsUseCase
from database import db
from infrastructure.database.unit_of_work import SqliteUnitOfWork
from src.cli.errors import CLIError, ImportError


def _build_uow() -> SqliteUnitOfWork:
    """Build a Unit of Work bound to the shared application database."""
    return SqliteUnitOfWork(db)


@click.command("import")
@click.argument("input_path", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Validate without persisting to database.",
)
@click.pass_obj
def import_cmd(obj: Any, input_path: Path, dry_run: bool) -> None:
    """Import models from a JSON file."""
    from src.cli.renderers.human import render_import_success
    from src.cli.renderers.json import render_json_success

    uow = _build_uow()
    import_models = ImportModelsUseCase(uow)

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

    try:
        success = import_models.execute(data)
    except Exception as exc:
        raise ImportError(
            f"Import failed: {exc}",
            verbose_detail=str(exc),
        ) from exc

    if not success:
        raise CLIError(
            "Import completed with errors. Check output for details.",
            error_code="PARTIAL_IMPORT",
        )

    if obj.format == "json":
        render_json_success(
            command="import",
            data={"file": str(input_path), "status": "imported"},
        )
    else:
        render_import_success(input_path)


__all__ = ["import_cmd"]
