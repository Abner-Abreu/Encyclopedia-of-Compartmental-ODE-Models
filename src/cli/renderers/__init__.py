"""CLI renderers package.

Provides human-readable (rich tables, colors) and machine-readable (JSON)
output rendering for all CLI commands.
"""

from . import human  # noqa: F401
from . import json as json_renderer  # noqa: F401

__all__ = ["human", "json_renderer"]
