"""CLI commands package.

Each command module registers a Click command with the main CLI group.
Commands follow the pattern:

    def register(cli_group): ...

and are imported and registered in src/cli/main.py::register_commands().
"""

from . import (
    add,
    delete,
    export,
    import_,
    search,
    view,
)
from . import list as list_cmd

__all__ = [
    "add",
    "delete",
    "export",
    "import_",
    "list_cmd",
    "search",
    "view",
]
