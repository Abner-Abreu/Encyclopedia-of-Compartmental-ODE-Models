# 001-cli-interface: Design Document

## Architecture

The CLI follows the existing Clean Architecture pattern:

- **Interface Layer**: `src/cli/` — Click-based command parser, renderers, validators
- **Service Layer**: `src/services/` — Reused `ServiceHandler` facade and sub-services
- **Data Layer**: `src/database/` — Reused Peewee models and `db` connection
- **DTO Layer**: `src/dtos/` — Reused `ModelInfoDto`, `ParamInfoDto`, etc.

## Module Structure

```
src/cli/
├── __init__.py
├── main.py              # Click entry point, global flags, command group
├── config.py            # CLI configuration (paths, defaults)
├── commands/            # One module per command
│   ├── __init__.py
│   ├── add.py
│   ├── list.py
│   ├── view.py
│   ├── delete.py
│   ├── search.py
│   ├── import_.py
│   └── export.py
├── renderers/           # Output formatting
│   ├── __init__.py
│   ├── human.py         # Rich tables, colors, panels
│   └── json.py          # Machine-readable JSON output
├── validators/          # CLI input validation
│   ├── __init__.py
│   └── cli_validators.py
└── errors.py            # Custom CLI exceptions with error codes
```

## Command Design

Each command module follows this pattern:

- `register(cli_group)` — registers the command with Click
- `callback(**kwargs)` — the actual command logic
- Uses `ServiceHandler` for business logic
- Delegates output to renderers based on `--format` flag

## Renderer Design

### Human Renderer (`renderers/human.py`)

- Uses `rich` library for colorized tables, panels, progress bars
- Interactive prompts via `click.prompt` / `click.confirm`
- Color coding: green for success, red for errors, yellow for warnings

### JSON Renderer (`renderers/json.py`)

- Output structure:

  ```json
  {
    "meta": {
      "command": "list",
      "count": N,
      "page": 1,
      "total": M,
      "execution_time_ms": 12.3
    },
    "data": [...],
    "errors": null
  }
  ```

- Errors use structured format:

  ```json
  {
    "error_code": "VALIDATION_ERROR",
    "field": "name",
    "message": "Name must be at least 8 characters"
  }
  ```

## Error Handling

Custom exception hierarchy in `errors.py`:

- `CLIError` — base exception with `error_code` and `message`
- `ValidationError` — error_code: "VALIDATION_ERROR", exit code 2
- `NotFoundError` — error_code: "NOT_FOUND", exit code 3
- `ServiceError` — error_code: "SERVICE_ERROR", exit code 1

All exceptions caught at the CLI entry point and rendered appropriately based on `--format`.

## Configuration

Configuration file at `~/.config/encyclopedia/config.toml` (via `platformdirs`):

```toml
[database]
db_path = "~/.local/share/Encyclopedia Of Compartmental ODE Models/encyclopedia.db"

[cli]
default_format = "human"
max_results_per_page = 50
```

## Exit Codes

| Code | Meaning | Usage |
| ------ | --------- | ------- |
| 0 | Success | Command completed successfully |
| 1 | Error | General error (database, service, etc.) |
| 2 | Validation Error | Input validation failed |
| 3 | Not Found | Requested resource not found |

## Dependency Changes

Add to `requirements.txt`:

```
click>=8.1.0
rich>=13.0.0
pydantic>=2.0.0
```

## Testing Strategy

- Unit tests: `tests/unit/test_cli_*.py` (in-memory SQLite)
- Integration tests: `tests/integration/test_cli_*.py` (testcontainers SQLite)
- Dual-mode testing: every command tested with both `--format human` and `--format json`
