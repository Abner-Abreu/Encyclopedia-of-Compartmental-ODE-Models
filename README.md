# Encyclopedia of Compartmental ODE Models

Desktop application (Python 3.14+) for managing compartmental ODE models, their parameters, compartments, and associated scientific literature. The project stores and processes ODE models to support Symbolic Regression, both classic and ML-based. It provides both a graphical user interface (GUI) and a command-line interface (CLI).

## Stack

- Python 3.14 or higher
- [SQLite](https://www.sqlite.org/) + [Peewee](https://peewee.readthedocs.io/) (ORM)
- [Tkinter](https://docs.python.org/3/library/tkinter.html) (GUI)
- [Click](https://click.palletsprojects.com/) (CLI framework)
- [Rich](https://rich.readthedocs.io/) (human-readable CLI output with tables and colors)
- [Pydantic](https://docs.pydantic.dev/) (data validation and settings management)

## Requirements

- Python 3.14 or higher
- pip

### Python dependencies

| Package | Minimum version | Purpose |
| --------- | ----------------- | --------- |
| peewee | 4.1.2 | ORM for database access |
| platformdirs | 4.11.0 | Resolve OS-appropriate data directories |
| click | 8.1.0 | CLI framework |
| rich | 13.0.0 | Rich terminal output (tables, colors) |
| pydantic | 2.0.0 | Data validation and settings |

## Installation

```bash
git clone https://github.com/Abner-Abreu/Encyclopedia-of-Compartmental-ODE-Models.git
```

```bash
cd Encyclopedia-of-Compartmental-ODE-Models
```

```bash
pip install -r requirements.txt
```

> [!NOTE]
> You can skip installing `requirements.txt` if you already have:
>
> - `peewee 4.1.2 or higher`
> - `platformdirs 4.11.0 or higher`
> - `click 8.1.0 or higher`
> - `rich 13.0.0 or higher`
> - `pydantic 2.0.0 or higher`

To install the CLI entry point (`encyclopedia` command):

```bash
pip install -e .
```

## Running the Application

### GUI

```bash
python -m src.gui.main
```

The GUI uses Tkinter and supports adding, searching, viewing, and deleting models through a graphical interface.

### CLI (Command Line Interface)

The CLI provides a dual interface (human-readable + JSON) for managing ODE models. AI agents should use `--format json`.

```bash
encyclopedia --help
```

Available commands:

| Command | Purpose |
| --------- | --------- |
| `encyclopedia add` | Create a model non-interactively |
| `encyclopedia list` | List models with filters |
| `encyclopedia view` | View full model details |
| `encyclopedia delete` | Delete a model |
| `encyclopedia search` | Search models |
| `encyclopedia import` | Import models from JSON |
| `encyclopedia export` | Export all models to JSON |

> [!NOTE]
> Global flags must be placed **before** the subcommand. For example:
> `encyclopedia --format json add --json '...'` works,
> but `encyclopedia add --json '...' --format json` does not.

Global flags: `--format json`, `--db-path`, `--verbose`, `--quiet`, `--config`, `--help-json`

Example — add a model via JSON:

```bash
encyclopedia --format json add --json '{"name":"model_sir_01", ...}'
```

For a complete AI agent integration guide, see `docs/cli_ai_agent.md`.

## Database Location

The database file (`encyclopedia.db`) is automatically created in your **Documents folder** inside a directory named `Encyclopedia Of Compartmental ODE Models`:

- **Windows**: `C:\Users\<YourUser>\Documents\Encyclopedia Of Compartmental ODE Models\`
- **macOS**: `/Users/<YourUser>/Documents/Encyclopedia Of Compartmental ODE Models/`
- **Linux**: `/home/<YourUser>/Documents/Encyclopedia Of Compartmental ODE Models/`

> [!NOTE]
> The database is created automatically on first run. No manual setup is required.

## Import and Export

Instead of entering data manually through the UI, you can use the CLI or the scripts in [`src/scripts`](src/scripts) to automate it.

### Import Models from JSON

```bash
encyclopedia --format json import <input_path>
```

Or using the script:

```bash
python src/scripts/import_from_json.py <input_path>
```

Example:

```bash
encyclopedia --format json import data/import_example.json
```

The JSON file must contain a `"models"` array with one or more model objects. See the example in [`data/import_example.json`](data/import_example.json).

### Export Models to JSON

```bash
encyclopedia --format json export --output <output_path>
```

Or using the script:

```bash
python src/scripts/export_to_json.py <output_path>
```

## Data Model / JSON Schema

Models are imported from and exported to JSON. The top-level object contains a `"models"` array:

```json
{
  "models": [
    {
      "name": "MODEL_NAME",
      "situation": {
        "name": "SIT_NAME",
        "description": "Description of the situation in which the model is used"
      },
      "article": {
        "name": "ARTICLE_NAME",
        "author": "Author Name",
        "date": "YYYY-MM-DD"
      },
      "data": {
        "name": "DAT_NAME",
        "place": "Location where the data was obtained",
        "source": "Source of the data, it can be a url or similar",
        "date": "YYYY-MM-DD"
      },
      "compartments": [
        {
          "name": "COMP_NAME",
          "expression": "Mathematical expression of the compartment for this model"
        }
      ],
      "params": [
        {
          "name": "PARAM_NAME",
          "linear": true,
          "symbol": "alpha",
          "meaning": "Parameter meaning for this model",
          "min_value": 0,
          "max_value": 100
        }
      ]
    }
  ]
}
```

Fields:

- `name` (required): Unique model identifier, snake_case, 8–100 chars
- `situation` (required): Associated situation with `name` and `description`
- `article` (required): Associated article with `name`, `author`, and `date` (ISO 8601)
- `data` (optional): Experimental data entry with `name`, `place`, `source`, `date`
- `compartments` (required, non-empty): List with `name` (8–100 chars) and `expression`
- `params` (required, non-empty): List with `name` (8–100 chars), `linear`, `symbol`, `meaning`, and optional `min_value`/`max_value` (min ≤ max)

An example file ready to import is at [`data/import_example.json`](data/import_example.json).

## Testing

```bash
# All tests
pytest -v

# Unit tests only (in-memory SQLite)
pytest tests/unit -v

# Integration tests only (temporary SQLite fixtures)
pytest tests/integration -v

# Single test
pytest tests/unit/test_<name>.py -v
```

### Test Conventions

- Naming: `test_<unit>_<scenario>_<expected>`
- File suffix: `_unit` for `tests/unit/`, `_integration` for `tests/integration/`
- Type hints required always; Google-style docstrings
- Minimum coverage: unit ≥ 90%, integration ≥ 70%
- Before commit: `pytest` and `pip-audit` must pass

See `AGENTS.md` for full coding standards, guardrails, and PR instructions.

## Spec-Driven Development

Features are developed from specs living in `specs/NNN-<feature>/` with `requirements.md`, `design.md`, and `tasks.md`. Before implementing a feature, read the corresponding spec files and follow `tasks.md` in order.

## Project Structure

```
src/domain/        — pure domain entities, errors, repository protocols (zero I/O, no Peewee)
src/application/   — use cases and DTOs; depends only on domain
src/infrastructure/— Peewee tables, repository implementations, Unit of Work, mappers
src/container.py   — composition root; builds all use cases with bound repositories
src/gui/           — graphical user interface (Tkinter)
src/scripts/       — I/O automations (import/export)
src/cli/           — command line interface (Click-based, dual human/AI interface)
src/gui/main.py    — entry point (GUI)
tests/unit/        — unit tests (in-memory SQLite)
tests/integration/ — integration tests (temporary SQLite fixtures)
data/              — example datasets (read-only) + generated model JSONs
docs/              — project documentation
specs/             — feature specifications (requirements, design, tasks)
```
