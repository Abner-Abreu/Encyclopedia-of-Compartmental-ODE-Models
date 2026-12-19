"""CLI commands package.

Each command module registers a Click command with the main CLI group.
Commands follow the pattern:

    def register(cli_group): ...

and are imported and registered in src/cli/main.py::register_commands().
"""

from . import add  # noqa: F401
from . import list as list_cmd  # noqa: F401
from . import view  # noqa: F401
from . import delete  # noqa: F401
from . import search  # noqa: F401
from . import import_  # noqa: F401
from . import export  # noqa: F401

__all__ = [
    "add",
    "list_cmd",
    "view",
    "delete",
    "search",
    "import_",
    "export",
]
