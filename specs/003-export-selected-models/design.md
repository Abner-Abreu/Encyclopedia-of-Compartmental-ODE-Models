# 003-export-selected-models: Design Document

## Architecture

Follows the existing Clean Architecture pattern:

- **Interface Layer**: `src/cli/commands/export.py` — Click command parser; delegates to the container use case and renderers.
- **Application Layer**: `src/application/use_cases/export_models.py` — `ExportModelsUseCase` (optionally extended to accept names per Q3).
- **Data Layer**: `src/infrastructure/database/repositories/model_repository.py` — `get_full(name)` (raises domain `NotFoundError` if missing); `find_filtered(None)` for all models.
- **DTO Layer**: `src/domain/models/model_info.py` — `ModelInfo` aggregate.

## Command Design

### CLI signature (Q1-a: positional variadic)

```
encyclopedia export [NAME]... --output <file>
```

- `[NAME]...` is a variadic positional argument (`nargs=-1`). Empty → export all.
- `--output -o` remains required.
- Example: `encyclopedia export sir seir --output models.json`

### Use case change (Q3-a: extend `ExportModelsUseCase`)

Extend `ExportModelsUseCase.execute(names: list[str] | None = None)`:

- `names=None` → current behavior (`find_filtered(None)` + `get_full` each).
- `names=[...]` → iterate names in order; for each, call `get_full(name)`; catch domain `NotFoundError`, warn, skip; collect found models; deduplicate while preserving first-occurrence order.
- Returns `list[ModelInfo]` of successfully retrieved models.

Missing-name behavior (Q2-b: skip with warning):

- Per-model: catch `NotFoundError`, log warning (human) / include in `meta.warnings` (JSON), continue.
- If zero models found after filtering, still write empty `models: []` with `total_models: 0` (not an error).

### Output file structure (Q4-a: always wrapper)

```json
{
  "exported_at": "2026-12-30T...Z",
  "total_models": N,
  "models": [ { model dict }, ... ]
}
```

Stable schema for all cases. `total_models` = count of successfully exported models.

Each model dict matches the existing shape:

```json
{
  "name": "...",
  "situation": { "name": "...", "description": "..." },
  "article": { "name": "...", "author": "...", "date": "..." },
  "compartments": [ { "name": "...", "expression": "..." } ],
  "params": [
    { "name": "...", "linear": true, "symbol": "...", "meaning": "...", "min_value": ..., "max_value": ... }
  ],
  "data": { "name": "...", "place": "...", "date": "...", "source": "..." }  // optional
}
```

### Rendering

- Human: `render_export_success(output, count)` (already exists).
- JSON: `render_json_success(command="export", data={"file": str(output), "models_exported": count})` (already exists).

### Errors

Reuse existing `cli.errors`: `ExportError` (exit 1), `NotFoundError` (exit 3), `ValidationError` (exit 2), `CLIError` (exit 1).

## Module Structure (unchanged)

```
src/cli/
└── commands/
    └── export.py        # modified: add name parameter(s)
src/application/use_cases/
└── export_models.py     # modified (Q3a): optional names parameter
```

## Deprecation

- `src/scripts/export_to_json.py` — deleted (use `encyclopedia export`)
- `src/scripts/import_from_json.py` — deleted (use `encyclopedia import`)

## Testing Strategy

- Unit tests: `tests/unit/test_cli_export_selected_unit.py` (in-memory SQLite).
  - export all (no names)
  - export single existing model
  - export multiple existing models
  - export non-existent model (per Q2)
  - duplicate names dedup
  - `--format json` and `--format human`
- Integration tests: `tests/integration/test_cli_export_selected_integration.py` (temp SQLite fixtures).
  - full round-trip: add models → export selected → verify file contents
- Coverage: unit ≥ 90%, integration ≥ 70%.

## Exit Codes

| Code | Meaning |
| ------ | --------- |
| 0 | Success |
| 1 | General error (file write, service) |
| 2 | Validation error (bad name format) |
| 3 | Not found (per Q2 if fail-fast) |
