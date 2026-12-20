"""Unit tests for src.cli.validators.__init__ (lines 7-9).

Covers the package import which re-exports cli_validators.
"""

from src.cli.validators import cli_validators  # noqa: F401  (line 7-8)


def test_validators_init_exports_cli_validators():
    """Importing the validators package exposes cli_validators (line 9)."""
    from src.cli.validators import __all__

    assert "cli_validators" in __all__
    assert cli_validators is not None
