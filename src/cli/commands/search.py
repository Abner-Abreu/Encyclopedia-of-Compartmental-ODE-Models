"""Search command: search models by various criteria."""

from types import SimpleNamespace
from typing import TYPE_CHECKING

import click

from domain.model_filters import ModelFilters
from src.cli.errors import CLIError

if TYPE_CHECKING:
    from cli.main import CliContext


def _hydrate_for_list(models, container):
    """Convert DomainModel entities into renderer-compatible objects.

    The renderers expect each item to expose ``.name`` and ``.article``
    where ``.article`` is an object with ``.name`` and ``.date``.
    DomainModel only carries the article *name* string, so we look up the
    article to hydrate the missing fields.
    """
    hydrated = []
    uow_repos = container.list_models.uow
    for m in models:
        article_obj = None
        if m.article:
            try:
                a = uow_repos.articles.get(m.article)
                article_obj = SimpleNamespace(name=a.name, date=a.date)
            except Exception:
                article_obj = SimpleNamespace(name=m.article, date=None)
        hydrated.append(SimpleNamespace(name=m.name, article=article_obj))
    return hydrated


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
    obj: CliContext,
    name_contains: str | None,
    parameter_contains: str | None,
    compartment_contains: str | None,
    situation_contains: str | None,
    article_contains: str | None,
    all_linear: bool,
) -> None:
    """Search models matching the given criteria."""
    from src.cli.renderers.human import render_list_human
    from src.cli.renderers.json import render_json_list

    list_models = obj.container.list_models

    filters = ModelFilters(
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
            f"Search failed: {exc}",
            verbose_detail=str(exc),
        ) from exc

    hydrated = _hydrate_for_list(models, obj.container)

    if obj.format == "json":
        render_json_list(
            command="search",
            models=hydrated,
            page=1,
            limit=len(hydrated),
            total=len(hydrated),
        )
    else:
        render_list_human(hydrated, 1, len(hydrated), len(hydrated))


__all__ = ["search_cmd"]
