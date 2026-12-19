"""List command: list models with optional filtering."""

from typing import Any, Optional

import click

from src.cli.errors import CLIError


@click.command("list")
@click.option(
    "--name-contains",
    type=str,
    default=None,
    help="Filter models by name (partial match).",
)
@click.option(
    "--parameter-contains",
    type=str,
    default=None,
    help="Filter models by parameter name (partial match).",
)
@click.option(
    "--compartment-contains",
    type=str,
    default=None,
    help="Filter models by compartment name (partial match).",
)
@click.option(
    "--situation-contains",
    type=str,
    default=None,
    help="Filter models by situation name (partial match).",
)
@click.option(
    "--article-contains",
    type=str,
    default=None,
    help="Filter models by article name (partial match).",
)
@click.option(
    "--all-linear",
    is_flag=True,
    default=False,
    help="Only show models with all linear parameters.",
)
@click.option(
    "--page",
    type=int,
    default=1,
    help="Page number for pagination (default: 1).",
)
@click.option(
    "--limit",
    type=int,
    default=50,
    help="Maximum results per page (default: 50).",
)
@click.pass_obj
def list_cmd(
    obj: Any,
    name_contains: Optional[str],
    parameter_contains: Optional[str],
    compartment_contains: Optional[str],
    situation_contains: Optional[str],
    article_contains: Optional[str],
    all_linear: bool,
    page: int,
    limit: int,
) -> None:
    """List models with optional filtering."""
    from src.services import ServiceHandler
    from src.dtos import FiltersDto
    from src.cli.renderers.human import render_list_human
    from src.cli.renderers.json import render_json_list

    service = ServiceHandler()

    filters = FiltersDto(
        name_contains=name_contains,
        parameter_contains=parameter_contains,
        compartment_contains=compartment_contains,
        situation_contains=situation_contains,
        article_contains=article_contains,
        all_linear=all_linear,
    )

    try:
        models = service.to_list(filters=filters)
    except Exception as exc:
        raise CLIError(
            f"Failed to list models: {exc}",
            verbose_detail=str(exc),
        )

    # Pagination
    total = len(models)
    start = (page - 1) * limit
    end = start + limit
    paginated = models[start:end]

    if obj.format == "json":
        render_json_list(
            command="list",
            models=paginated,
            page=page,
            limit=limit,
            total=total,
        )
    else:
        render_list_human(models, page, limit, total)


__all__ = ["list_cmd"]
