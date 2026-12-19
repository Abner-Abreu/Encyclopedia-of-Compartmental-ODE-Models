"""CLI configuration management.

Reads configuration from a TOML file and environment variables,
with sensible defaults for database path and output format.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

try:
    import tomllib  # Python 3.11+
except ImportError:  # pragma: no cover
    import tomli as tomllib  # type: ignore

from platformdirs import user_config_path, user_documents_path

from database.database_config import init_db


APP_NAME = "Encyclopedia Of Compartmental ODE Models"
DEFAULT_DB_FILENAME = "encyclopedia.db"
DEFAULT_MAX_RESULTS = 50


@dataclass(frozen=True)
class CLIConfig:
    """Immutable CLI configuration.

    Attributes:
        db_path: Path to the SQLite database file.
        config_path: Path to the configuration file (if any).
        default_format: Default output format ("human" or "json").
        max_results_per_page: Maximum results per page for list commands.
    """

    db_path: Optional[str] = None
    config_path: Optional[str] = None
    default_format: str = "human"
    max_results_per_page: int = DEFAULT_MAX_RESULTS

    @classmethod
    def load(cls, config_path: Optional[str] = None) -> "CLIConfig":
        """Load configuration from file, falling back to defaults.

        Args:
            config_path: Optional path to a TOML configuration file.

        Returns:
            A CLIConfig instance with values from file or defaults.
        """
        config_path = config_path or str(user_config_path() / APP_NAME / "config.toml")
        db_path: Optional[str] = None
        default_format = "human"
        max_results = DEFAULT_MAX_RESULTS

        try:
            with open(config_path, "rb") as f:
                data = tomllib.load(f)

            db_section = data.get("database", {})
            cli_section = data.get("cli", {})

            db_path = db_section.get("db_path")
            default_format = cli_section.get("default_format", "human")
            max_results = cli_section.get("max_results_per_page", DEFAULT_MAX_RESULTS)
        except (FileNotFoundError, tomllib.TOMLDecodeError, KeyError):
            # Use defaults if config file is missing or malformed
            pass

        # Determine default database path if not provided
        if db_path is None:
            db_dir = user_documents_path() / APP_NAME
            db_dir.mkdir(parents=True, exist_ok=True)
            db_path = str(db_dir / DEFAULT_DB_FILENAME)

        # Initialize the database
        init_db()

        return cls(
            db_path=db_path,
            config_path=config_path,
            default_format=default_format,
            max_results_per_page=max_results,
        )
