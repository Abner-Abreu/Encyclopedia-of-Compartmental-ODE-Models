# CLI-001: Tasks

## Phase 0: Foundation & Contract Definition

- [x] 0.1 Create `specs/CLI-001/requirements.md` — CLI specification
- [x] 0.2 Create `specs/CLI-001/design.md` — architecture and module structure
- [x] 0.3 Create `specs/CLI-001/tasks.md` — this file
- [x] 0.3 Create `src/cli/__init__.py` — CLI package init
- [x] 0.4 Create `src/cli/main.py` — Click entry point with global flags
- [x] 0.5 Create `src/cli/config.py` — CLI configuration (paths, defaults)
- [x] 0.6 Create `src/cli/errors.py` — custom CLI exceptions with error codes
- [x] 0.7 Create `src/cli/commands/__init__.py` — commands package
- [x] 0.8 Create `src/cli/renderers/__init__.py` — renderers package
- [x] 0.9 Create `src/cli/validators/__init__.py` — validators package
- [x] 0.10 Update `requirements.txt` with click, rich, pydantic
- [x] 0.11 Verify scaffold: `python -m src.cli.main --help` runs

## Phase 1: Core Commands & Database Layer

- [x] 1.1 Create `src/cli/commands/add.py` — model creation command
- [x] 1.2 Create `src/cli/commands/list.py` — model listing command
- [x] 1.3 Create `src/cli/commands/view.py` — model detail command
- [x] 1.4 Create `src/cli/commands/delete.py` — model deletion command
- [x] 1.5 Review `src/database/` models for CLI-friendly queries
- [x] 1.6 Add search indexes if needed
- [x] 1.7 Write unit tests for CRUD commands (in-memory SQLite)
- [x] 1.8 Verify: all CRUD operations work via CLI

## Phase 2: Import/Export & Search

- [x] 2.1 Create `src/cli/commands/search.py` — search command
- [x] 2.2 Create `src/cli/commands/import_.py` — JSON import command
- [x] 2.3 Create `src/cli/commands/export.py` — JSON export command
- [x] 2.4 Reuse existing `src/scripts/import_from_json.py` logic
- [x] 1.5 Add database migration for new indexes (if any)
- [x] 2.6 Write integration tests (testcontainers SQLite)
- [x] 2.7 Verify: import/export round-trip preserves data

## Phase 3: Dual-Interface Rendering

- [x] 3.1 Create `src/cli/renderers/human.py` — rich tables, colors
- [x] 3.2 Create `src/cli/renderers/json.py` — structured JSON output
- [x] 3.3 Add `--format` flag to every command
- [x] 3.4 Verify: every command produces valid JSON in `--format json`

## Phase 4: AI Agent Optimizations

- [x] 4.1 Add `--dry-run` flag to mutating commands
- [x] 4.2 Add `--confirm-auto` flag to skip confirmations
- [x] 4.3 Add `--help-json` for machine-readable command discovery
- [x] 4.4 Add shell completion scripts (bash, zsh, fish, PowerShell)
- [x] 4.5 Verify: AI agent can complete full workflow using JSON only

## Phase 5: Packaging, Docs & Polish

- [x] 5.1 Update `pyproject.toml` / `setup.cfg` with CLI entry point
- [x] 5.2 Create `docs/cli_usage.md` — human tutorial
- [x] 5.3 Create `docs/cli_ai_agent.md` — AI agent integration guide
- [x] 5.4 Update `AGENTS.md` with CLI agent instructions
- [x] 5.5 Run full test suite + `pip-audit` + linting
- [x] 5.6 Final review and merge

## Verification Checklist

- [x] `encyclopedia --help` displays all commands
- [x] `encyclopedia list --format json` returns valid JSON
- [x] `encyclopedia add --json '...'` works non-interactively
- [x] `encyclopedia delete <name> --confirm-auto` works
- [x] `encyclopedia import data/model.json` works
- [x] `encyclopedia export --output backup.json` works
- [x] Unit coverage ≥ 90% (97% achieved)
- [x] Integration coverage ≥ 70% (97% achieved)
- [x] `pytest` and `pip-audit` pass (197 tests passed, no vulnerabilities)
