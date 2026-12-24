"""Command line entry point for the Encyclopedia of Compartmental ODE Models.

Provides a dual-interface CLI (human-readable and machine-readable JSON)
for managing compartmental ODE models, their parameters, compartments,
and associated scientific literature.

Usage:
    encyclopedia [GLOBAL_FLAGS] COMMAND [ARGS] [OPTIONS]

Global Flags:
    --db-path PATH       Path to SQLite database
    --format FORMAT      human (default) | json
    --verbose / -v       Increase verbosity
    --quiet / -q         Suppress non-essential output
    --config PATH        Config file path
    --help               Show help
    --version            Show version

Commands:
    add                  Add a new model
    list                 List models with optional filters
    view                 View full model details
    delete               Delete a model
    search               Search models by name/param/compartment/article
    import               Import models from JSON file
    export               Export models to JSON file
    init                 Initialize database / config

Example:
    encyclopedia list --format json
    encyclopedia add --json '{"name": "...", ...}'
    encyclopedia view model-123 --format human

"""

import sys

import click

from container import build_container

from . import __version__
from .config import CLIConfig
from .errors import CLIError, NotFoundError, ValidationError

# ---------------------------------------------------------------------------
# Exit codes
# ---------------------------------------------------------------------------

EXIT_SUCCESS = 0
EXIT_ERROR = 1
EXIT_VALIDATION = 2
EXIT_NOT_FOUND = 3


# ---------------------------------------------------------------------------
# Click group with built-in error rendering
# ---------------------------------------------------------------------------


class EncycloGroup(click.Group):
    """Custom Click group that catches CLI errors and renders them
    according to the requested output format (human or json)."""

    def invoke(self, ctx: click.Context) -> object:
        try:
            return super().invoke(ctx)
        except CLIError as exc:
            from .renderers.human import render_human_error
            from .renderers.json import render_json_error

            fmt = getattr(ctx.obj, "format", "human") if ctx.obj else "human"
            verbose = getattr(ctx.obj, "verbose", False) if ctx.obj else False

            if isinstance(exc, ValidationError):
                code = EXIT_VALIDATION
                error_code = "VALIDATION_ERROR"
            elif isinstance(exc, NotFoundError):
                code = EXIT_NOT_FOUND
                error_code = "NOT_FOUND"
            elif isinstance(exc, CLIError):
                code = EXIT_ERROR
                error_code = exc.error_code
            else:
                code = EXIT_ERROR
                error_code = "INTERNAL_ERROR"

            if fmt == "json":
                render_json_error(error_code, str(exc), verbose=verbose)
            else:
                render_human_error(error_code, str(exc), verbose=verbose)

            ctx.exit(code)


# ---------------------------------------------------------------------------
# Click context object
# ---------------------------------------------------------------------------


class CliContext:
    """Holds CLI state shared across commands."""

    def __init__(
        self,
        db_path: str | None = None,
        fmt: str = "human",
        verbose: bool = False,
        quiet: bool = False,
        config_path: str | None = None,
    ) -> None:
        self.config = CLIConfig(db_path=db_path, config_path=config_path)
        self.format = fmt
        self.verbose = verbose
        self.quiet = quiet
        self.container = build_container(db_path=db_path)


# ---------------------------------------------------------------------------
# Error handler
# ---------------------------------------------------------------------------


def handle_error(exc: Exception, fmt: str = "human", verbose: bool = False) -> int:
    """Render an exception and return the appropriate exit code.

    Args:
        exc: The exception to handle.
        fmt: Output format ("human" or "json").
        verbose: Whether to include traceback details.

    Returns:
        Exit code corresponding to the error type.

    """
    from .renderers.human import render_human_error
    from .renderers.json import render_json_error

    if isinstance(exc, ValidationError):
        code = EXIT_VALIDATION
        error_code = "VALIDATION_ERROR"
    elif isinstance(exc, NotFoundError):
        code = EXIT_NOT_FOUND
        error_code = "NOT_FOUND"
    elif isinstance(exc, CLIError):
        code = EXIT_ERROR
        error_code = "CLI_ERROR"
    else:
        code = EXIT_ERROR
        error_code = "INTERNAL_ERROR"

    if fmt == "json":
        render_json_error(error_code, str(exc), verbose=verbose)
    else:
        render_human_error(error_code, str(exc), verbose=verbose)

    return code


# ---------------------------------------------------------------------------
# CLI group
# ---------------------------------------------------------------------------


@click.group(name="encyclopedia", cls=EncycloGroup, invoke_without_command=True)
@click.option(
    "--db-path",
    type=click.Path(exists=False, dir_okay=False, path_type=str),
    default=None,
    help="Path to SQLite database file.",
)
@click.option(
    "--format",
    "-f",
    type=click.Choice(["human", "json"], case_sensitive=False),
    default="human",
    help="Output format: human (default) or json.",
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    default=False,
    help="Increase verbosity.",
)
@click.option(
    "--quiet",
    "-q",
    is_flag=True,
    default=False,
    help="Suppress non-essential output.",
)
@click.option(
    "--config",
    type=click.Path(exists=False, dir_okay=False, path_type=str),
    default=None,
    help="Path to configuration file.",
)
@click.option(
    "--help-json",
    is_flag=True,
    default=False,
    help="Output machine-readable command discovery as JSON.",
)
@click.version_option(version=__version__, prog_name="encyclopedia")
@click.pass_context
def cli(
    ctx: click.Context,
    db_path: str | None,
    format: str,
    verbose: bool,
    quiet: bool,
    config: str | None,
    help_json: bool,
) -> None:
    """Encyclopedia of Compartmental ODE Models - CLI.

    Desktop application for managing compartmental ODE models with their
    parameters, compartments, and associated scientific literature.

    Use ``encyclopedia COMMAND --help`` for command-specific help.
    """
    if help_json:
        import json as _json

        commands = {}
        for name, cmd in cli.commands.items():
            commands[name] = {
                "help": cmd.help or "",
                "params": [
                    {
                        "name": p.name,
                        "opts": getattr(p, "opts", []),
                        "help": p.help or "",
                        "required": getattr(p, "required", False),
                        "type": str(p.type),
                    }
                    for p in cmd.params
                    if p.name != "obj"
                ],
            }
        output = {
            "command": "encyclopedia",
            "help": cli.help or "",
            "commands": commands,
        }
        click.echo(_json.dumps(output, indent=2, ensure_ascii=False))
        return

    if ctx.invoked_subcommand is None:
        click.echo(cli.get_help(ctx))
        return

    cfg = CLIConfig.load(config_path=config)
    ctx.obj = CliContext(
        db_path=cfg.db_path,
        fmt=format or cfg.default_format,
        verbose=verbose,
        quiet=quiet,
        config_path=config,
    )


# ---------------------------------------------------------------------------
# Command registration
# ---------------------------------------------------------------------------


def register_commands() -> None:
    """Import and register all CLI commands with the main group."""
    # Import here to avoid circular imports
    from src.cli.commands.add import add_cmd
    from src.cli.commands.delete import delete_cmd
    from src.cli.commands.export import export_cmd
    from src.cli.commands.import_ import import_cmd
    from src.cli.commands.list import list_cmd
    from src.cli.commands.search import search_cmd
    from src.cli.commands.view import view_cmd

    cli.add_command(add_cmd)
    cli.add_command(list_cmd)
    cli.add_command(view_cmd)
    cli.add_command(delete_cmd)
    cli.add_command(search_cmd)
    cli.add_command(import_cmd)
    cli.add_command(export_cmd)


# Register commands at module import time
register_commands()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main() -> int:
    """Main entry point for the encyclopedia CLI.

    Returns:
        Exit code (0=success, 1=error, 2=validation, 3=not found).

    """
    try:
        cli(obj={})  # type: ignore[call-arg]
        return EXIT_SUCCESS
    except ValidationError as exc:
        return handle_error(exc, fmt="human", verbose=False)
    except NotFoundError as exc:
        return handle_error(exc, fmt="human", verbose=False)
    except CLIError as exc:
        return handle_error(exc, fmt="human", verbose=False)
    except Exception as exc:  # pylint: disable=broad-except
        return handle_error(exc, fmt="human", verbose=True)


if __name__ == "__main__":
    sys.exit(main())
