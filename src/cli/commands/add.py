"""Add command: create a new ODE model.

Supports both interactive mode (prompting for fields) and non-interactive
mode via --json for AI agent scripting.
"""

from datetime import date
from typing import Any

import click

from application.use_cases.create_model import CreateModelUseCase
from database import db
from domain.errors import DuplicateError
from infrastructure.database.unit_of_work import SqliteUnitOfWork
from src.cli.errors import CLIError, ServiceError, ValidationError
from src.dtos import (
    ArticleDto,
    CompartmentDto,
    DataDto,
    ModelInfoDto,
    ParamInfoDto,
    SituationDto,
)


def _parse_date(value: str) -> date:
    """Parse an ISO-format date string into a ``date`` object.

    Args:
        value: Date string in YYYY-MM-DD format.

    Returns:
        A date object.

    Raises:
        ValidationError: If the string is not a valid ISO date.
    """
    try:
        return date.fromisoformat(value.strip())
    except (ValueError, AttributeError) as exc:
        raise ValidationError(
            f"Invalid date format: '{value}'. Expected YYYY-MM-DD.",
            error_code="INVALID_DATE",
            verbose_detail=str(exc),
        ) from exc


def _build_uow() -> SqliteUnitOfWork:
    """Build a Unit of Work bound to the shared application database."""
    return SqliteUnitOfWork(db)


@click.command("add")
@click.option(
    "--json",
    "json_input",
    type=str,
    default=None,
    help="JSON string containing model data (non-interactive mode).",
)
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Validate without persisting to database.",
)
@click.option(
    "--confirm-auto",
    is_flag=True,
    default=False,
    help="Skip confirmation prompts.",
)
@click.pass_obj
def add_cmd(obj: Any, json_input: str | None, dry_run: bool, confirm_auto: bool) -> None:
    """Add a new model to the encyclopedia."""
    from src.cli.renderers.human import render_add_success
    from src.cli.renderers.json import render_json_success

    uow = _build_uow()
    create_model = CreateModelUseCase(uow)

    if json_input:
        # Non-interactive mode for AI agents
        import json as _json

        try:
            data = _json.loads(json_input)
        except _json.JSONDecodeError as exc:
            raise ValidationError(
                f"Invalid JSON input: {exc}",
                verbose_detail=str(exc),
            ) from exc

        model_info = _parse_model_info(data)
    else:
        # Interactive mode for humans
        if not confirm_auto:
            click.echo("Adding a new model. Provide the following details:")
        model_info = _interactive_add(confirm_auto=confirm_auto)

    if dry_run:
        if obj.format == "json":
            from src.cli.renderers.json import render_json_success

            render_json_success(
                command="add",
                data={"name": model_info.name, "status": "validated", "dry_run": True},
            )
        else:
            click.echo("[DRY-RUN] Model would be created (not persisted):")
            click.echo(f"  Name: {model_info.name}")
        return

    try:
        success = create_model.execute(model_info)
    except DuplicateError as exc:
        raise CLIError(
            f"Model '{model_info.name}' already exists.",
            error_code="MODEL_EXISTS",
        ) from exc
    except Exception as exc:
        raise ServiceError(
            f"Failed to create model: {exc}",
            verbose_detail=str(exc),
        ) from exc

    if not success:
        raise CLIError(
            f"Model '{model_info.name}' already exists or validation failed.",
            error_code="MODEL_EXISTS",
        )

    if obj.format == "json":
        render_json_success(
            command="add",
            data={"name": model_info.name, "status": "created"},
        )
    else:
        render_add_success(model_info.name)


def _parse_model_info(data: dict[str, Any]) -> ModelInfoDto:
    """Parse a ModelInfoDto from a JSON dict.

    Args:
        data: Dictionary with model data.

    Returns:
        A populated ModelInfoDto.

    Raises:
        ValidationError: If required fields are missing or invalid.
    """
    name = data.get("name", "").strip()
    if not name:
        raise ValidationError("Model name is required.", error_code="MISSING_NAME")

    if len(name) < 8:
        raise ValidationError(
            f"Model name '{name}' must contain at least 8 characters.",
            error_code="NAME_TOO_SHORT",
        )

    # Situation
    sit_data = data.get("situation", {})
    situation = SituationDto(
        name=sit_data.get("name", "SIT_DEFAULT"),
        description=sit_data.get("description", ""),
    )

    # Article
    art_data = data.get("article", {})
    article = ArticleDto(
        name=art_data.get("name", "ART_DEFAULT"),
        author=art_data.get("author", "Unknown"),
        date=_parse_date(art_data.get("date", "2024-01-01")),
    )

    # Data (optional)
    data_entry = None
    if data.get("data"):
        dat_data = data["data"]
        data_entry = DataDto(
            name=dat_data.get("name", "DAT_DEFAULT"),
            place=dat_data.get("place", "Unknown"),
            date=_parse_date(dat_data.get("date", "2024-01-01")),
            source=dat_data.get("source", ""),
        )

    # Compartments
    compartments = [
        CompartmentDto(
            name=comp_data.get("name", "").strip(),
            expression=comp_data.get("expression", "").strip(),
        )
        for comp_data in data.get("compartments", [])
    ]

    # Parameters
    params = [
        ParamInfoDto(
            name=param_data.get("name", "").strip(),
            linear=param_data.get("linear", False),
            symbol=param_data.get("symbol", "").strip(),
            meaning=param_data.get("meaning", "").strip(),
            min_value=param_data.get("min_value"),
            max_value=param_data.get("max_value"),
        )
        for param_data in data.get("params", [])
    ]

    return ModelInfoDto(
        name=name,
        compartments=compartments,
        params=params,
        situation=situation,
        article=article,
        data=data_entry,
    )


def _interactive_add(confirm_auto: bool = False) -> ModelInfoDto:
    """Interactively prompt the user for model data.

    Args:
        confirm_auto: If True, skip confirmation prompts.

    Returns:
        A populated ModelInfoDto.
    """
    click.echo("\n--- Add New Model ---")

    name = click.prompt("Model name (snake_case, min 8 chars)", type=str)
    if len(name) < 8:
        raise ValidationError(
            f"Model name '{name}' must contain at least 8 characters.",
            error_code="NAME_TOO_SHORT",
        )

    sit_name = click.prompt("Situation name", type=str, default="SIT_DEFAULT")
    sit_desc = click.prompt("Situation description", type=str, default="")

    art_name = click.prompt("Article title", type=str)
    art_author = click.prompt("Article author", type=str)
    art_date = click.prompt("Article date (YYYY-MM-DD)", type=str, default="2024-01-01")

    num_comps = click.prompt("Number of compartments", type=int, default=1)
    compartments = []
    for i in range(num_comps):
        comp_name = click.prompt(f"Compartment {i + 1} name", type=str)
        comp_expr = click.prompt(f"Compartment {i + 1} expression (ODE)", type=str)
        compartments.append(CompartmentDto(name=comp_name, expression=comp_expr))

    num_params = click.prompt("Number of parameters", type=int, default=1)
    params = []
    for i in range(num_params):
        param_name = click.prompt(f"Parameter {i + 1} name", type=str)
        param_symbol = click.prompt(f"Parameter {i + 1} symbol", type=str)
        param_meaning = click.prompt(f"Parameter {i + 1} meaning", type=str)
        param_linear = click.confirm(f"Is parameter '{param_name}' linear?", default=True)
        params.append(
            ParamInfoDto(
                name=param_name,
                linear=param_linear,
                symbol=param_symbol,
                meaning=param_meaning,
            )
        )

    situation = SituationDto(name=sit_name, description=sit_desc)
    article = ArticleDto(name=art_name, author=art_author, date=art_date)

    return ModelInfoDto(
        name=name,
        compartments=compartments,
        params=params,
        situation=situation,
        article=article,
        data=None,
    )


__all__ = ["add_cmd"]
