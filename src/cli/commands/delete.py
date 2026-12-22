"""Delete command: remove a model from the encyclopedia."""

from typing import Any

import click

from domain.errors import NotFoundError as DomainNotFoundError
from src.cli.errors import CLIError, NotFoundError


@click.command("delete")
@click.argument("name", type=str)
@click.option(
    "--confirm-auto",
    is_flag=True,
    default=False,
    help="Skip confirmation prompt.",
)
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Validate without persisting to database.",
)
@click.pass_obj
def delete_cmd(obj: Any, name: str, confirm_auto: bool, dry_run: bool) -> None:
    """Delete a model from the encyclopedia."""
    from src.cli.renderers.human import render_delete_success
    from src.cli.renderers.json import render_json_success
    from src.services import ServiceHandler

    service = ServiceHandler()

    # Verify model exists
    try:
        service.get_by_id(name)
    except (ValueError, DomainNotFoundError):
        raise NotFoundError(
            f"Model '{name}' not found.",
            error_code="MODEL_NOT_FOUND",
        ) from None

    if dry_run:
        if obj.format == "json":
            render_json_success(
                command="delete",
                data={"name": name, "status": "validated", "dry_run": True},
            )
        else:
            click.echo(f"[DRY-RUN] Model '{name}' would be deleted (not persisted).")
        return

    # Confirmation
    if (
        not confirm_auto
        and obj.format == "human"
        and not click.confirm(f"Are you sure you want to delete '{name}'?")
    ):
        click.echo("Deletion cancelled.")
        return

    try:
        success = service.delete(name)
    except Exception as exc:
        raise CLIError(
            f"Failed to delete model: {exc}",
            verbose_detail=str(exc),
        ) from exc

    if not success:
        raise NotFoundError(
            f"Model '{name}' not found.",
            error_code="MODEL_NOT_FOUND",
        )

    if obj.format == "json":
        render_json_success(command="delete", data={"name": name, "status": "deleted"})
    else:
        render_delete_success(name)


__all__ = ["delete_cmd"]
