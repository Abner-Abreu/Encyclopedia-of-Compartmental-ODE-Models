# CLI-003: Selective JSON Export (Single or List of Models)

## Overview

Extend the existing `export` command so that, in addition to exporting **all** models
(default, unchanged behavior), it can export a **single model** or a **specific list of
models** identified by name. When one or more model names are provided, only those
models are written to the output JSON file. When no names are provided, every model is
exported exactly as today.

## Goals

- `encyclopedia export --output backup.json` — exports all models (existing behavior,
  unchanged).
- `encyclopedia export lotka_volterra --output model.json` — exports a single model.
- `encyclopedia export sir seir --output models.json` — exports the listed models.
- Works with both `--format human` and `--format json`.
- Consistent exit codes: 0 = success, 1 = error, 2 = validation, 3 = not found.
- Reuse the existing `ExportModelsUseCase` / repository layer; do not modify the GUI.

## Non-Goals

- Adding a new top-level command (update the existing `export` command).
- Changing the export file schema for the all-models case.
- Network/server functionality or new database schema.

## Deprecation

- `src/scripts/export_to_json.py` and `src/scripts/import_from_json.py` are deprecated and will be removed. They are superseded by `encyclopedia export` and `encyclopedia import` which provide richer features (selective export, `--format json/human`, `--dry-run`, `--confirm-auto`, structured exit codes, validation).

## Design Decisions (resolved)

| # | Question | Decision | Rationale |
| --- | ---------- | ---------- | ----------- |
| Q1 | How are model names passed to `export`? | **(a) Positional variadic**: `export <NAME>... --output file.json` | Consistent with `view <name>`; empty = all models |
| Q2 | Missing name behavior? | **(b) Skip with warning**, export found | Matches `import` behavior: show exported vs skipped |
| Q3 | Filter logic location? | **(a) Extend `ExportModelsUseCase.execute(names=None)`** | Single source of truth; no CLI-layer filtering |
| Q4 | Output JSON for single model? | **(a) Always keep wrapper schema** | Stable schema for all cases; predictable for AI agents |

## Functional Requirements

| ID | Requirement | Priority |
| ---- | ------------- | ---------- |
| FR-01 | `export --output <file>` with no names exports all models (unchanged) | P0 |
| FR-02 | `export <NAME> --output <file>` exports exactly one model by name | P0 |
| FR-03 | `export <NAME1> <NAME2> ... --output <file>` exports exactly the listed models | P0 |
| FR-04 | Duplicate names in the request are handled deterministically (dedup or error) | P1 |
| FR-05 | Requesting a non-existent model behaves per Q2 decision | P0 |
| FR-06 | `--format json` emits structured `{"meta","data","errors"}` output | P0 |
| FR-07 | `--format human` emits a human success message | P0 |
| FR-08 | Output file written with UTF-8, indent=2, ensure_ascii=False (matching current export) | P0 |
| FR-09 | Model names validated as snake_case, 8–100 chars (per AGENTS.md) | P1 |

## Constraints

- Python 3.14+, type hints required, Google-style docstrings.
- No new runtime dependencies.
- All names snake_case.
- Do not modify `pyproject.toml` to make ruff pass; do not add `# noqa`.
- Do not modify existing files in `data/` or `specs/` other than this new spec.

## Acceptance Criteria

- `encyclopedia export --output /tmp/all.json` exports every model (exit 0).
- `encyclopedia export --format json export <NAME> --output /tmp/one.json` exits 0 and the file contains exactly that one model.
- `encyclopedia export --format json export <NAME1> <NAME2> --output /tmp/two.json` exits 0 and the file contains exactly those two models.
- Non-existent name behaves per the Q2 decision (documented exit code).
- Unit tests ≥ 90%, integration tests ≥ 70%; `pytest` and `pip-audit` green.
