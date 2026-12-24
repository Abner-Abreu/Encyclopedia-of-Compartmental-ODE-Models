"""List command: list models with optional filtering."""

from types import SimpleNamespace
from typing import Any

import click

from application.use_cases.list_models import ListModelsUseCase
from database import db
from infrastructure.database.unit_of_work import SqliteUnitOfWork
from src.cli.errors import CLIError


def _build_uow() -> SqliteUnitOfWork:
    """Build a Unit of Work bound to the shared application database."""
    return SqliteUnitOfWork(db)


def _hydrate_for_list(models, uow: SqliteUnitOfWork):
    """Convert DomainModel entities into renderer-compatible objects.

    The renderers expect each item to expose ``.name`` and ``.article``
    where ``.article`` is an object with ``.name`` and ``.date``.
    DomainModel only carries the article *name* string, so we look up the
    article to hydrate the missing fields.
    """
    hydrated = []
    for m in models:
        article_obj = None
        if m.article:
            try:
                a = uow.articles.get(m.article)
                article_obj = SimpleNamespace(name=a.name, date=a.date)
            except Exception:
                article_obj = SimpleNamespace(name=m.article, date=None)
        hydrated.append(SimpleNamespace(name=m.name, article=article_obj))
    return hydrated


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
    name_contains: str | None,
    parameter_contains: str | None,
    compartment_contains: str | None,
    situation_contains: str | None,
    article_contains: str | None,
    all_linear: bool,
    page: int,
    limit: int,
) -> None:
    """List models with optional filtering."""
    from src.cli.renderers.human import render_list_human
    from src.cli.renderers.json import render_json_list
    from src.dtos import FiltersDto

    uow = _build_uow()
    list_models = ListModelsUseCase(uow)

    filters = FiltersDto(
        name_contains=name_contains,
        parameter_contains=parameter_contains,
        compartment_contains=compartment_contains,
        situation_contains=situation_contains,
        article_contains=article_contains,
        all_linear=all_linear,
    )

    try:
        models = list_models.execute(filters=filters)
    except Exception as exc:
        raise CLIError(
            f"Failed to list models: {exc}",
            verbose_detail=str(exc),
        ) from exc

    hydrated = _hydrate_for_list(models, uow)

    # Pagination
    total = len(hydrated)
    start = (page - 1) * limit
    end = start + limit
    paginated = hydrated[start:end]

    if obj.format == "json":
        render_json_list(
            command="list",
            models=paginated,
            page=page,
            limit=limit,
            total=total,
        )
    else:
        render_list_human(hydrated, page, limit, total)


__all__ = ["list_cmd"]
