# AGENTS.md

## Project Overview

Desktop application (Python 3.14+) for managing compartmental ODE models, their parameters, compartments, and associated scientific literature. The project stores and processes ODE models to support Symbolic Regression, both classic and ML-based. It provides both a graphical user interface (GUI) and a command-line interface (CLI).

## Repository Structure

- src/domain/ — pure domain entities, errors, and repository protocols (zero I/O, no Peewee)
- src/application/ — use cases and DTOs; depends only on domain
- src/infrastructure/ — Peewee tables, repository implementations, Unit of Work, mappers
- src/container.py — composition root; builds all use cases with bound repositories
- src/gui/ — graphical user interface (Tkinter)
- src/gui/main.py — GUI entry point
- src/scripts/ — I/O automations (import/export)
- src/cli/ — command line interface (Click-based, dual human/AI interface)
- src/cli/main.py — CLI entry point
- tests/unit/ — unit tests (temporary SQLite files)
- tests/integration/ — integration tests (temporary SQLite fixtures)
- data/ — example datasets (read-only) + generated model JSONs
- docs/ — project documentation
- .opencode/skill/ — agent skills (e.g., pdf_to_ode_json.md for PDF to JSON conversion)

## Setup

    pip install -r requirements.txt

## Commands

    # All tests
    pytest -v

    # Unit tests only (temporary SQLite files)
    pytest tests/unit -v

    # Integration tests only
    pytest tests/integration -v

    # Single test
    pytest tests/unit/test_<name>.py -v

    # Debug
    pytest tests/unit/test_<name>.py -k "test_name" --pdb

## Code Style

- Type hints required always.
- Google-style docstrings.
- PEP 8; type vars use CapWords short names (`T`, `AnyStr`), with `_co`/`_contra` suffixes only for variance.
- Validate inputs at boundaries (fail fast).

## Linting (Ruff)

- Rules are configured in `pyproject.toml` under `[tool.ruff]` and `[tool.ruff.lint]`.
- Selected rule sets: `E`, `W`, `F`, `I`, `B`, `UP`, `C4`, `SIM`, `PERF`, `RET`, `TCH`, `RUF`.
- `E501` (max line length) is ignored; line length is managed by the formatter.
- Lint targets: `src/` and `tests/` only.
- Before commit: `ruff check src/ tests/` and `ruff format --check src/ tests/` must pass.

## Testing

- Naming: `test_<unit>_<scenario>_<expected>`.
- File suffix: append `_unit` to test files in `tests/unit/` and `_integration` to test files in `tests/integration/` (e.g. `test_cli_add_unit.py`, `test_cli_add_integration.py`).
- Minimum coverage: combined codebase coverage >= 90% (`fail_under = 90` in pyproject.toml).
- tests/unit uses temporary SQLite files; tests/integration uses temporary SQLite fixtures (conftest).
- Strict pytest config (`xfail_strict`, `filterwarnings = ["error"]`, `--strict-markers`, `--strict-config`, `-ra`) runs on every `pytest` invocation automatically.
- Code coverage is **not** on by default. Run `pytest tests/unit tests/integration --cov=src --cov-report=term-missing` to measure coverage and enforce `fail_under = 90`.
- On Windows, running all GUI tests in one `pytest` session can hit a Tcl/Tk interpreter limitation ("tk.tcl couldn't be read" / "grab failed: another application has grab"). If this occurs, run GUI test files separately (e.g., `pytest tests/unit/test_gui_unit.py tests/unit/test_gui_main_unit.py ...`).

- Before commit: `pytest` must pass (strict config active) and `pytest tests/unit tests/integration --cov=src --cov-report=term-missing` must pass (>= 90% coverage).

## Guardrails (Never do)

- Do not modify existing files in data/ (adding new model JSONs is allowed)
- Do not edit already-applied Peewee migrations; create a new one.
- Do not commit .env, secrets, or PII data.
- Do not add new dependencies without justifying it in the PR.
- Do not commit directly to main or develop.
- Do not modify files in specs/.
- Do not modify `pyproject.toml` to make ruff pass.
- Do not add `# noqa` tags.

## PR Instructions

- Branch: `feature/<name>` or `bugfix/<name>` from `develop`; `hotfix/<v>` from `main`.
- Title: `[<module>] <short description>`.
- Before opening PR: pytest and `pip-audit -r requirements.txt` green (audit only project dependencies, not the full environment).
- Data schema: docs/data-models.md.

## Spec-Driven Development

- Specs live in `specs/NNN-<feature>/` with `requirements.md`, `design.md`, `tasks.md`.
- Before implementing a feature, read the corresponding spec files.
- Follow `tasks.md` in order; verify each task before moving to the next.
- If code and spec diverge, the spec wins — update the code, not the spec.

## Agent Skills

- Skills live in `.opencode/skill/` and provide specialized workflows
- **pdf_to_ode_json.md**: Convert PDF articles to ODE model JSON files for the encyclopedia
  - Usage: Follow the skill's process to extract models from PDFs and create JSON in `data/`
  - Output: One JSON per article named `{year}_{topic}_model.json`
  - Validates: JSON structure only (no database import required)

## CLI Agent Instructions

The CLI (`src/cli/`) provides a dual-interface (human + JSON) for managing ODE models.
AI agents should use `--format json` for all interactions.

For a complete AI agent integration guide, see `docs/cli_ai_agent.md`.

> [!NOTE]
> Global flags must be placed **before** the subcommand. Use `encyclopedia --format json <command> ...`, not `encyclopedia <command> ... --format json`.

### Key commands for agents

| Command | Purpose | Key flags |
| --------- | --------- | ----------- |
| `encyclopedia --help-json` | Discover commands and parameters | None |
| `encyclopedia add --json '...'` | Create a model non-interactively | `--json`, `--dry-run`, `--confirm-auto` |
| `encyclopedia --format json list` | List models with filters | `--name-contains`, `--parameter-contains`, `--compartment-contains`, `--situation-contains`, `--article-contains`, `--all-linear`, `--page`, `--limit` |
| `encyclopedia --format json view <name>` | View full model details | None |
| `encyclopedia --format json delete <name> --confirm-auto` | Delete a model | `--confirm-auto`, `--dry-run` |
| `encyclopedia --format json search ...` | Search models | Same filters as `list` |
| `encyclopedia --format json import <file>` | Import models from JSON | `--dry-run` |
| `encyclopedia --format json export --output <file>` | Export all models | `--output` / `-o` |

### Output schema

All commands return JSON with `meta`, `data`, and `errors` keys. Check the
process exit code: 0=success, 1=error, 2=validation, 3=not found.

### Global flags (place before subcommand)

`--format json`, `--db-path`, `--verbose`, `--quiet`, `--config`, `--help-json`

### Validation

Model names must be snake_case, 8–100 chars. Compartment/parameter names also
8–100 chars. Dates must be ISO (YYYY-MM-DD). `min_value` ≤ `max_value`.
Compartments and params arrays must be non-empty.
