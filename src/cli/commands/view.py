"""View command: display full model details."""

from typing import Any

import click

from domain.errors import NotFoundError as DomainNotFoundError
from src.cli.errors import CLIError, NotFoundError


@click.command("view")
@click.argument("name", type=str)
@click.pass_obj
def view_cmd(obj: Any, name: str) -> None:
    """View full details of a model."""
    from src.cli.renderers.human import render_view_human
    from src.cli.renderers.json import render_json_view
    from src.services import ServiceHandler

    service = ServiceHandler()

    try:
        info = service.get_all(name)
    except (ValueError, DomainNotFoundError):
        raise NotFoundError(
            f"Model '{name}' not found.",
            error_code="MODEL_NOT_FOUND",
        ) from None
    except Exception as exc:
        raise CLIError(
            f"Failed to retrieve model: {exc}",
            verbose_detail=str(exc),
        ) from exc

    if obj.format == "json":
        render_json_view(command="view", model_info=info)
    else:
        render_view_human(info)


__all__ = ["view_cmd"]
