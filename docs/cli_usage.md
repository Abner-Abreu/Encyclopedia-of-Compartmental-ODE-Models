# CLI Usage Guide

This guide covers the command-line interface (CLI) for the Encyclopedia of
Compartmental ODE Models. The CLI serves both human operators and AI agents,
with dual output modes: human-readable (colorized tables via `rich`) and
machine-readable JSON.

## Installation

### From source

```bash
pip install -e .
```

This installs the `encyclopedia` entry point and the required dependencies
(`click`, `rich`, `pydantic`).

### Shell completion

Enable tab-completion for your shell with the one-liner install script:

**Bash / Zsh / Fish** (Linux, macOS, or Git Bash / WSL on Windows):

```bash
# From a URL:
curl -fsSL https://raw.githubusercontent.com/Abner-Abreu/Encyclopedia-of-Compartmental-ODE-Models/main/src/cli/completion/install.sh | bash

# Or, from a local checkout:
./src/cli/completion/install.sh
```

**PowerShell** (native Windows):

```powershell
# One-liner:
powershell -ExecutionPolicy Bypass -File .\src\cli\completion\install.ps1

# Or, from a local checkout:
.\src\cli\completion\install.ps1
```

The installer detects your shell and adds a `source` (or dot-source) line to your
shell profile (`.bashrc`, `.zshrc`, `$PROFILE`, or Fish's completions directory).
Reload your profile or restart your shell after installation.

Alternatively, source the completion file directly:

- Bash: `source src/cli/completion/encyclopedia-completion.bash`
- Zsh: `source src/cli/completion/encyclopedia-completion.zsh`
- Fish: copy to `~/.config/fish/completions/encyclopedia.fish`
- PowerShell: `. src/cli/completion/encyclopedia-completion.ps1`

## Global flags

These flags apply to every command and must appear **before** the subcommand
name:

| Flag | Short | Description |
| ------ | ------- | ------------- |
| `--db-path` | | Path to SQLite database file |
| `--format` | `-f` | Output format: `human` (default) or `json` |
| `--verbose` | `-v` | Increase verbosity |
| `--quiet` | `-q` | Suppress non-essential output |
| `--config` | | Path to configuration file |
| `--help-json` | | Output machine-readable command discovery as JSON |
| `--help` | | Show help |
| `--version` | | Show version |

## Commands

### `encyclopedia add`

Create a new ODE model.

**Non-interactive (AI agent / scripting):**

```bash
encyclopedia add --json '{
  "name": "sir_model_01",
  "situation": {"name": "epidemic", "description": "Disease outbreak"},
  "article": {"name": "Kermack 1927", "author": "W.O. Kermack", "date": "1927-01-01"},
  "compartments": [{"name": "susceptible", "expression": "dS/dt = -beta*S*I"}],
  "params": [{"name": "beta", "linear": false, "symbol": "β", "meaning": "transmission rate"}]
}' --format json
```

**Interactive (human):**

```bash
encyclopedia add
```

Flags: `--json`, `--dry-run`, `--confirm-auto`

### `encyclopedia list`

List models with optional filtering and pagination.

```bash
encyclopedia list --format json
encyclopedia list --name-contains sir --format json
encyclopedia list --all-linear --format json
encyclopedia list --page 1 --limit 20 --format human
```

Flags: `--name-contains`, `--parameter-contains`, `--compartment-contains`,
`--situation-contains`, `--article-contains`, `--all-linear`, `--page`,
`--limit`

### `encyclopedia view`

View full details of a model.

```bash
encyclopedia view sir_model_01 --format json
encyclopedia view sir_model_01 --format human
```

Argument: `name` (required)

### `encyclopedia delete`

Delete a model.

```bash
encyclopedia delete sir_model_01 --confirm-auto --format json
encyclopedia delete sir_model_01 --dry-run --format human
```

Arguments: `name` (required)

Flags: `--confirm-auto`, `--dry-run`

### `encyclopedia search`

Search models by name, parameter, compartment, situation, or article.

```bash
encyclopedia search --parameter-contains beta --format json
encyclopedia search --all-linear --format human
```

Flags: `--name-contains`, `--parameter-contains`, `--compartment-contains`,
`--situation-contains`, `--article-contains`, `--all-linear`

### `encyclopedia import`

Import models from a JSON file.

```bash
encyclopedia import data/model.json --format json
encyclopedia import data/model.json --dry-run --format human
```

Argument: `input_path` (required)

Flags: `--dry-run`

### `encyclopedia export`

Export all models to a JSON file.

```bash
encyclopedia export --output backup.json --format json
encyclopedia export --output backup.json --format human
```

Flags: `--output` / `-o` (required)

## Output formats

### `--format human` (default)

Colorized tables and panels via the `rich` library. Suitable for interactive
terminal use.

### `--format json`

Structured JSON with `meta`, `data`, and `errors` keys:

```json
{
  "meta": {
    "command": "list",
    "count": 2,
    "page": 1,
    "total": 20,
    "execution_time_ms": 12.3
  },
  "data": [...],
  "errors": null
}
```

Errors use the same envelope:

```json
{
  "meta": {"command": "error", "count": 0, "page": 1, "total": 0, "execution_time_ms": 0},
  "data": null,
  "errors": {
    "error_code": "NOT_FOUND",
    "message": "Model 'xyz' not found."
  }
}
```

## Exit codes

| Code | Meaning |
| ------ | --------- |
| 0 | Success |
| 1 | General error |
| 2 | Validation error |
| 3 | Not found |

## Machine-readable command discovery

```bash
encyclopedia --help-json
```

Outputs JSON describing every available command, its parameters, option names,
help text, and required status. This enables AI agents to discover and drive
the CLI without parsing human-readable help text.

## AI agent workflow example

A full workflow using JSON only:

```bash
# 1. Create a model
encyclopedia add --json '{"name":"sir_01",...}' --format json

# 2. List all models
encyclopedia list --format json

# 3. View details
encyclopedia view sir_01 --format json

# 4. Export backup
encyclopedia export --output backup.json --format json

# 5. Delete (non-interactive)
encyclopedia delete sir_01 --confirm-auto --format json
```

## Configuration

Configuration is read from `~/.config/Encyclopedia Of Compartmental ODE Models/config.toml`:

```toml
[database]
db_path = "~/.local/share/Encyclopedia Of Compartmental ODE Models/encyclopedia.db"

[cli]
default_format = "human"
max_results_per_page = 50
```

Flags on the command line override config file values.
