"""Human-readable output renderer using the `rich` library.

Provides colorized tables, panels, prompts, and progress bars for
human operators using the CLI interactively.
"""

from typing import Any, List, Optional

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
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
        console.print(f"\n[green]✓[/green] Model '{model_name}' created successfully.\n")
    else:
        print(f"Model '{model_name}' created successfully.")


def render_list_human(
    models: List[Any],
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
        console.print(f"\n[green]✓[/green] Model '{model_name}' deleted successfully.\n")
    else:
        print(f"Model '{model_name}' deleted successfully.")


def render_import_success(file_path: Any) -> None:
    """Render a success message for import."""
    if console:
        console.print(f"\n[green]✓[/green] Imported models from '{file_path}'.\n")
    else:
        print(f"Imported models from '{file_path}'.")


def render_export_success(file_path: Any, count: int) -> None:
    """Render a success message for export."""
    if console:
        console.print(f"\n[green]✓[/green] Exported {count} model(s) to '{file_path}'.\n")
    else:
        print(f"Exported {count} model(s) to '{file_path}'.")


def render_human_error(error_code: str, message: str, verbose: bool = False) -> None:
    """Render an error message in human-readable format."""
    if console:
        console.print(f"\n[red]✗[/red] [{error_code}] {message}\n")
        if verbose:
            console.print(f"[dim]Verbose: {message}[/dim]\n")
    else:
        print(f"[{error_code}] {message}")
