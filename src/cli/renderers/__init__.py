"""CLI renderers package.

Provides human-readable (rich tables, colors) and machine-readable (JSON)
output rendering for all CLI commands.
"""

from . import human
from . import json as json_renderer

__all__ = ["human", "json_renderer"]
