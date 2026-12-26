"""Human-readable output renderer using the `rich` library.

Provides colorized tables, panels, prompts, and progress bars for
human operators using the CLI interactively.
"""

from typing import Any

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text
except ImportError:  # pragma: no cover
    Console = None  # type: ignore[assignment]
    Table = None  # type: ignore[assignment]
    Panel = None  # type: ignore[assignment]
    Text = None  # type: ignore[assignment]

console = Console() if Console else None


def render_add_success(model_name: str) -> None:
    """Render a success message for model creation."""
    if console:
        console.print(f"\n[green]+[/green] Model '{model_name}' created successfully.\n")
    else:
        print(f"Model '{model_name}' created successfully.")


def render_list_human(
    models: list[Any],
    page: int,
    limit: int,
    total: int,
) -> None:
    """Render a paginated table of models."""
    if console:
        table = Table(title=f"Models (page {page}, showing {len(models)} of {total})")
        table.add_column("Name", style="cyan", no_wrap=True)
        table.add_column("Article", style="green")
        table.add_column("Date", style="yellow")

        for m in models:
            article = getattr(m, "article", None)
            table.add_row(
                m.name,
                getattr(article, "name", "N/A") if article else "N/A",
                str(getattr(article, "date", "N/A")) if article else "N/A",
            )

        console.print(table)
        console.print(f"\nPage {page} of {(total + limit - 1) // limit}")
    else:
        print(f"Models (page {page}, showing {len(models)} of {total}):")
        for m in models:
            print(f"  {m.name} - {getattr(m, 'article_name', 'N/A')}")


def render_view_human(info: Any) -> None:
    """Render full model details."""
    if console:
        panel = Panel(
            f"[bold cyan]Name:[/bold cyan] {info.name}\n"
            f"[bold green]Situation:[/bold green] {info.situation.name}\n"
            f"[bold yellow]Article:[/bold yellow] {info.article.name}\n"
            f"[bold magenta]Compartments:[/bold magenta] {len(info.compartments)}\n"
            f"[bold blue]Parameters:[/bold blue] {len(info.params)}",
            title=f"Model: {info.name}",
            border_style="blue",
        )
        console.print(panel)
    else:
        print(f"Model: {info.name}")
        print(f"Situation: {info.situation.name}")
        print(f"Article: {info.article.name}")


def render_delete_success(model_name: str) -> None:
    """Render a success message for model deletion."""
    if console:
        console.print(f"\n[green]+[/green] Model '{model_name}' deleted successfully.\n")
    else:
        print(f"Model '{model_name}' deleted successfully.")


def render_import_success(file_path: Any) -> None:
    """Render a success message for import."""
    if console:
        console.print(f"\n[green]+[/green] Imported models from '{file_path}'.\n")
    else:
        print(f"Imported models from '{file_path}'.")


def render_import_result(
    file_path: Any,
    inserted: int,
    duplicated: int,
    invalid: int,
    total: int,
    inserted_names: list[str] | None = None,
    duplicated_names: list[str] | None = None,
    invalid_names: list[str] | None = None,
) -> None:
    """Render an import result summary with color-coded counts and model names.

    Args:
        file_path: Path of the imported JSON file.
        inserted: Number of models successfully inserted.
        duplicated: Number of models skipped because they already exist.
        invalid: Number of models skipped due to validation errors.
        total: Total number of model entries processed.
        inserted_names: Names of inserted models.
        duplicated_names: Names of duplicated models.
        invalid_names: Names of invalid models.
    """
    inserted_names = inserted_names or []
    duplicated_names = duplicated_names or []
    invalid_names = invalid_names or []

    if console:
        status_color = "green" if inserted == total else "yellow"
        status_text = "imported" if inserted == total else "partial"

        console.print(
            f"\n[bold {status_color}]+ Import status: {status_text}[/bold {status_color}]\n"
        )

        console.print(f"  File: '{file_path}'")
        console.print(f"  Total models: {total}")
        console.print(f"  [green]Inserted:[/green] {inserted}")
        console.print(f"  [yellow]Duplicated:[/yellow] {duplicated}")
        console.print(f"  [red]Invalid:[/red] {invalid}")

        if inserted_names:
            console.print("\n  [green]Inserted models:[/green]")
            for name in inserted_names:
                console.print(f"    - {name}")

        if duplicated_names:
            console.print("\n  [yellow]Duplicated models:[/yellow]")
            for name in duplicated_names:
                console.print(f"    - {name}")

        if invalid_names:
            console.print("\n  [red]Invalid models:[/red]")
            for name in invalid_names:
                console.print(f"    - {name}")

        console.print()
    else:
        parts = [f"Imported {inserted} of {total} model(s) from '{file_path}'"]
        if duplicated_names:
            parts.append(f"duplicated: {', '.join(duplicated_names)}")
        if invalid_names:
            parts.append(f"invalid: {', '.join(invalid_names)}")
        print("; ".join(parts) + ".")


def render_export_success(file_path: Any, count: int) -> None:
    """Render a success message for export."""
    if console:
        console.print(f"\n[green]✓[/green] Exported {count} model(s) to '{file_path}'.\n")
    else:
        print(f"Exported {count} model(s) to '{file_path}'.")


def render_human_error(error_code: str, message: str, verbose: bool = False) -> None:
    """Render an error message in human-readable format."""
    if console:
        console.print(f"\n[red]x[/red] [{error_code}] {message}\n")
        if verbose:
            console.print(f"[dim]Verbose: {message}[/dim]\n")
    else:
        print(f"[{error_code}] {message}")
