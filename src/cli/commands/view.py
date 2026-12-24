"""View command: display full model details."""

from typing import Any

import click

from application.use_cases.get_model_details import GetModelDetailsUseCase
from domain.errors import NotFoundError as DomainNotFoundError
from infrastructure.database.config import db
from infrastructure.database.unit_of_work import SqliteUnitOfWork
from src.cli.errors import CLIError, NotFoundError
from src.dtos import (
    ArticleDto,
    CompartmentDto,
    DataDto,
    ModelInfoDto,
    ParamInfoDto,
    SituationDto,
)


def _build_uow() -> SqliteUnitOfWork:
    """Build a Unit of Work bound to the shared application database."""
    return SqliteUnitOfWork(db)


def _to_model_info_dto(info) -> ModelInfoDto:
    """Convert a domain ``ModelInfo`` aggregate to a ``ModelInfoDto``."""
    return ModelInfoDto(
        name=info.name,
        compartments=[
            CompartmentDto(name=c.compartment, expression=c.expression) for c in info.compartments
        ],
        params=[
            ParamInfoDto(
                name=p.param,
                linear=p.linear,
                symbol=p.symbol,
                meaning=p.meaning,
                min_value=p.min_value,
                max_value=p.max_value,
            )
            for p in info.params
        ],
        situation=SituationDto(name=info.situation.name, description=info.situation.description),
        article=ArticleDto(
            name=info.article.name, author=info.article.author, date=info.article.date
        ),
        data=(
            DataDto(
                name=info.data.name,
                place=info.data.place,
                date=info.data.date,
                source=info.data.source,
            )
            if info.data is not None
            else None
        ),
    )


@click.command("view")
@click.argument("name", type=str)
@click.pass_obj
def view_cmd(obj: Any, name: str) -> None:
    """View full details of a model."""
    from src.cli.renderers.human import render_view_human
    from src.cli.renderers.json import render_json_view

    uow = _build_uow()
    get_model_details = GetModelDetailsUseCase(uow)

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

    dto = _to_model_info_dto(info)

    if obj.format == "json":
        render_json_view(command="view", model_info=dto)
    else:
        render_view_human(dto)


__all__ = ["view_cmd"]
