# CLI AI Agent Integration Guide

This guide explains how AI agents can interact with the Encyclopedia of
Compartmental ODE Models CLI using machine-readable JSON output only.

## Overview

The CLI is designed for dual use: humans and AI agents. All commands support
`--format json`, producing structured output with `meta`, `data`, and `errors`
keys. Agents can discover commands, create models, list/filter/search, view
details, import/export, and delete—all without parsing human-readable text.

## Command Discovery

### `--help-json`

Outputs machine-readable command discovery as JSON:

```bash
encyclopedia --help-json
```

Example response:

```json
{
  "command": "encyclopedia",
  "help": "...",
  "commands": {
    "add": {
      "help": "Add a new model to the encyclopedia.",
      "params": [
        {"name": "json_input", "opts": ["--json"], "help": "...", "required": false, "type": "STRING"},
        {"name": "dry_run", "opts": ["--dry-run"], "help": "...", "required": false, "type": "BOOL"},
        {"name": "confirm_auto", "opts": ["--confirm-auto"], "help": "...", "required": false, "type": "BOOL"}
      ]
    },
    "list": { ... },
    "view": { ... },
    "delete": { ... },
    "search": { ... },
    "import": { ... },
    "export": { ... }
  }
}
```

Each command lists its parameters with `name`, `opts` (CLI flags), `help`,
`required`, and `type`.

## Output Schema

Every successful command returns JSON:

```json
{
  "meta": {
    "command": "add",
    "count": 1,
    "page": 1,
    "total": 1,
    "execution_time_ms": 12.3
  },
  "data": { ... },
  "errors": null
}
```

Errors return the same envelope:

```json
{
  "meta": {
    "command": "error",
    "count": 0,
    "page": 1,
    "total": 0,
    "execution_time_ms": 0
  },
  "data": null,
  "errors": {
    "error_code": "NOT_FOUND",
    "message": "Model 'xyz' not found."
  }
}
```

## Exit Codes

| Code | Meaning |
| ------ | --------- |
| 0 | Success |
| 1 | General error |
| 2 | Validation error |
| 3 | Not found |

Agents should check `result.exit_code` (or process return code) to determine
success/failure.

## Global Flags

These flags apply to every command and must appear **before** the subcommand:

| Flag | Short | Description |
| ------ | ------- | ------------- |
| `--db-path` | | Path to SQLite database file |
| `--format` | `-f` | `human` (default) or `json` |
| `--verbose` | `-v` | Increase verbosity |
| `--quiet` | `-q` | Suppress non-essential output |
| `--config` | | Path to configuration file |
| `--help-json` | | Machine-readable command discovery |
| `--help` | | Show help |
| `--version` | | Show version |

## Commands Reference

### `add`

Create a new model non-interactively via `--json`.

```bash
encyclopedia add --json '{
  "name": "sir_model_01",
  "situation": {"name": "epidemic", "description": "Disease outbreak"},
  "article": {"name": "Kermack 1927", "author": "W.O. Kermack", "date": "1927-01-01"},
  "data": {"name": "dat_01", "place": "Lab", "date": "1927-01-01", "source": "url"},
  "compartments": [{"name": "susceptible", "expression": "dS/dt = -beta*S*I"}],
  "params": [{"name": "beta", "linear": false, "symbol": "β", "meaning": "transmission rate", "min_value": 0, "max_value": 100}]
}' --format json
```

**Required JSON fields:**

- `name` (string, min 8 chars, snake_case)
- `situation` (object with `name`)
- `article` (object with `name`, `author`, `date` in YYYY-MM-DD)
- `compartments` (non-empty array of objects with `name`, `expression`)
- `params` (non-empty array of objects with `name`, `symbol`, `meaning`)

**Optional JSON fields:**

- `data` (object with `name`, `place`, `date`, `source`)

Flags: `--dry-run`, `--confirm-auto`, `--format json`

### `list`

List models with optional filters.

```bash
encyclopedia list --format json
encyclopedia list --name-contains sir --format json
encyclopedia list --parameter-contains beta --format json
encyclopedia list --compartment-contains susceptible --format json
encyclopedia list --article-contains kermack --format json
encyclopedia list --situation-contains epidemic --format json
encyclopedia list --all-linear --format json
encyclopedia list --page 1 --limit 50 --format json
```

### `view`

View full model details.

```bash
encyclopedia view sir_model_01 --format json
```

### `delete`

Delete a model (non-interactive with `--confirm-auto`).

```bash
encyclopedia delete sir_model_01 --confirm-auto --format json
encyclopedia delete sir_model_01 --dry-run --format json
```

### `search`

Search models by various criteria (same filters as `list`).

```bash
encyclopedia search --name-contains sir --format json
```

### `import`

Import models from a JSON file.

```bash
encyclopedia import data/model.json --format json
encyclopedia import data/model.json --dry-run --format json
```

Import file format:

```json
{
  "models": [
    {
      "name": "...",
      "situation": { ... },
      "article": { ... },
      "data": { ... },
      "compartments": [ ... ],
      "params": [ ... ]
    }
  ]
}
```

### `export`

Export all models to a JSON file.

```bash
encyclopedia export --output backup.json --format json
```

## Agent Workflow Example

A complete JSON-only workflow:

```bash
# 1. Discover commands
encyclopedia --help-json

# 2. Create a model
encyclopedia add --json '{"name":"sir_01",...}' --format json

# 3. List all models
encyclopedia list --format json

# 4. View a specific model
encyclopedia view sir_01 --format json

# 5. Export backup
encyclopedia export --output backup.json --format json

# 6. Delete (non-interactive)
encyclopedia delete sir_01 --confirm-auto --format json
```

## Validation Rules

- Model names must be snake_case, 8–100 characters, starting with a letter
- Compartment names must be 8–100 characters
- Parameter names must be 8–100 characters
- Article/Situation names must be 8–100 characters
- Dates must be ISO format (YYYY-MM-DD) and not in the future
- `min_value` must not exceed `max_value`
- Compartments and params arrays must be non-empty
- `article.name`, `article.author`, `situation.name` are required

## Tips for Agents

1. Always use `--format json` for machine-readable output.
2. Check `exit_code` before parsing output; non-zero means failure.
3. Use `--dry-run` to validate changes without persisting.
4. Use `--confirm-auto` to skip interactive confirmation prompts.
5. Use `--help-json` to dynamically discover available commands and parameters.
6. The `data` field in the JSON output envelope contains the actual result;
   `meta` contains command metadata; `errors` is null on success.
