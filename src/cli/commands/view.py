"""View command: display full model details."""

from typing import TYPE_CHECKING

import click

from domain.errors import NotFoundError as DomainNotFoundError
from infrastructure.mappers import Mapper
from src.cli.errors import CLIError, NotFoundError

if TYPE_CHECKING:
    from cli.main import CliContext


@click.command("view")
@click.argument("name", type=str)
@click.pass_obj
def view_cmd(obj: CliContext, name: str) -> None:
    """View full details of a model."""
    from src.cli.renderers.human import render_view_human
    from src.cli.renderers.json import render_json_view

    get_model_details = obj.container.get_model_details
    mapper = Mapper()

    try:
        info = get_model_details.execute(name)
    except DomainNotFoundError:
        raise NotFoundError(
            f"Model '{name}' not found.",
            error_code="MODEL_NOT_FOUND",
        ) from None
    except Exception as exc:
        raise CLIError(
            f"Failed to retrieve model: {exc}",
            verbose_detail=str(exc),
        ) from exc

    dto = mapper.to_model_info_dto(info)

    if obj.format == "json":
        render_json_view(command="view", model_info=dto)
    else:
        render_view_human(dto)


__all__ = ["view_cmd"]
