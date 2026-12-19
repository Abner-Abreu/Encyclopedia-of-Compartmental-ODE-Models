"""Search command: search models by various criteria."""

from typing import Any, Optional

import click

from src.cli.errors import CLIError


@click.command("search")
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
@click.pass_obj
def search_cmd(
    obj: Any,
    name_contains: Optional[str],
    parameter_contains: Optional[str],
    compartment_contains: Optional[str],
    situation_contains: Optional[str],
    article_contains: Optional[str],
    all_linear: bool,
) -> None:
    """Search models matching the given criteria."""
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
            f"Search failed: {exc}",
            verbose_detail=str(exc),
        )

    if obj.format == "json":
        render_json_list(
            command="search",
            models=models,
            page=1,
            limit=len(models),
            total=len(models),
        )
    else:
        render_list_human(models, 1, len(models), len(models))


__all__ = ["search_cmd"]
