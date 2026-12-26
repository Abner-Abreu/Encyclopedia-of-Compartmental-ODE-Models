# CLI-001: Command Line Interface Specification

## Overview

Add a dual-interface CLI to the Encyclopedia of Compartmental ODE Models that serves both human operators and AI agents. The CLI reuses the existing Clean Architecture (Peewee ORM, services, DTOs) and exposes CRUD, import/export, and search operations via command-line commands.

## Goals

- Provide a command-line alternative to the Tkinter GUI
- Support both human-readable output (`--format human`) and machine-readable JSON output (`--format json`)
- Be scriptable and discoverable for AI agents (structured exit codes, stable JSON schema, `--help-json`)
- Reuse existing service layer (`ServiceHandler`, `ModelService`, `ParamService`, etc.) without modification
- Maintain the same database file (`encyclopedia.db`) as the GUI

## Non-Goals

- Replacing the GUI (both can coexist)
- New database schema (reuse existing Peewee models)
- Network/server functionality (local CLI only)

## User Stories

### Human User

1. As a human user, I can run `encyclopedia list` to see all models in a colorized table.
2. As a human user, I can run `encyclopedia add` and answer interactive prompts to create a model.
3. As a human user, I can run `encyclopedia view <name>` to see full model details.
4. As a human user, I can run `encyclopedia delete <name>` with confirmation prompt.
5. As a human user, I can run `encyclopedia search --parameter beta` to filter models.
6. As a human user, I can run `encyclopedia import data/model.json` to bulk-load models.
7. As a human user, I can run `encyclopedia export --output backup.json` to save all models.

### AI Agent

1. As an AI agent, I can call `encyclopedia list --format json` and parse structured JSON output.
2. As an AI agent, I can call `encyclopedia add --json '{"name": "...", ...}'` to create models non-interactively.
3. As an AI agent, I can interpret exit codes (0=success, 1=error, 2=validation, 3=not found).
4. As an AI agent, I can call `encyclopedia --help-json` to discover available commands and arguments.
5. As an AI agent, I can use `--dry-run` to validate changes without persisting.

## Functional Requirements

| ID | Requirement | Priority |
| ---- | ------------- | ---------- |
| FR-01 | CLI entry point `encyclopedia` available after `pip install -e .` | P0 |
| FR-02 | Global flags: `--db-path`, `--format`, `--verbose`, `--quiet`, `--config`, `--help`, `--version` | P0 |
| FR-03 | Commands: `add`, `list`, `view`, `delete`, `search`, `import`, `export`, `init` | P0 |
| FR-04 | `--format human` produces colorized tables via `rich` library | P0 |
| FR-05 | `--format json` produces structured JSON with `meta`, `data`, `errors` keys | P0 |
| FR-06 | Exit codes: 0=success, 1=error, 2=validation error, 3=not found | P0 |
| FR-07 | `--dry-run` flag on mutating commands (`add`, `delete`, `import`) | P1 |
| FR-08 | `--confirm-auto` flag to skip interactive confirmations | P1 |
| FR-09 | Shell completion scripts for bash, zsh, fish, PowerShell | P2 |
| FR-10 | `--help-json` outputs machine-readable command discovery | P2 |

## Constraints

- Python 3.14+ (consistent with project)
- No new runtime dependencies beyond `click`, `rich`, `pydantic` (to be added to requirements.txt)
- Must reuse existing `src/services/`, `src/database/`, `src/dtos/` modules
- Must not modify existing GUI code (`src/gui/`, `src/main.py`)
- All names must follow snake_case convention (per project style)
- Google-style docstrings required

## Acceptance Criteria

- `encyclopedia --help` displays all commands and global flags
- `encyclopedia list --format json` returns valid JSON with `meta`, `data`, `errors`
- `encyclopedia add --json '...'` creates a model without interactive prompts
- `encyclopedia delete <name> --confirm-auto` deletes without prompt
- `encyclopedia import data/model.json` imports models from JSON
- `encyclopedia export --output backup.json` exports all models
- Unit tests ≥ 90% coverage, integration tests ≥ 70%
- `pytest` and `pip-audit` pass
