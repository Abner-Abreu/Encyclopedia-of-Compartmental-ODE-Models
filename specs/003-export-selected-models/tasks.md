# CLI-003: Tasks

## Phase 0: Spec & Contract

- [x] 0.1 Create `specs/CLI-003/requirements.md` — this file
- [x] 0.2 Create `specs/CLI-003/design.md` — architecture and command design
- [x] 0.3 Create `specs/CLI-003/tasks.md` — this file
- [x] 0.4 Resolve open questions Q1–Q4 with the user (design decisions locked)

## Phase 1: Use Case & Repository Support

- [x] 1.1 Update `ExportModelsUseCase.execute(names: list[str] | None = None)`:
  - `names=None` → `find_filtered(None)` + `get_full` each (current behavior)
  - `names=[...]` → iterate names, `get_full(name)`, catch domain `NotFoundError`, warn+skip, dedup preserving order
  - Returns `list[ModelInfo]` of successfully retrieved models
- [x] 1.2 Add warnings list to return value or use case stores warnings for CLI to read
- [x] 1.3 Verify `get_full(name)` domain `NotFoundError` propagates correctly (already does)

## Phase 2: CLI Command Update

- [x] 2.1 Add variadic positional `names` argument (`nargs=-1`) to `export_cmd` (Q1-a)
- [x] 2.2 Validate each name: snake_case, 8–100 chars (FR-09) — reuse existing validators
- [x] 2.3 Deduplicate names while preserving order (first occurrence wins)
- [x] 2.4 Pass names to `export_models.execute(names)`; `None` when empty
- [x] 2.5 Keep `--output -o` required; write UTF-8 JSON indent=2 ensure_ascii=False
- [x] 2.6 Render human: `render_export_success(output, count)` + warn for skipped
- [x] 2.7 Render JSON: `render_json_success` with `meta.warnings` for skipped names

## Phase 3: Tests

- [x] 3.1 Unit tests (`tests/unit/test_cli_export_selected_unit.py`):
  - export all (no names)
  - export single existing model
  - export multiple existing models
  - export with non-existent names (warn+skip, partial success)
  - duplicate names in request (dedup)
  - `--format json` includes `meta.warnings`; `--format human` prints warnings
- [x] 3.2 Integration tests (`tests/integration/test_cli_export_selected_integration.py`):
  - full round-trip: add models → export selected → verify file contents + warnings
- [x] 3.3 Run `pytest tests/unit tests/integration` and confirm coverage thresholds

## Phase 4: Verification & Polish

- [x] 4.1 `ruff check src/ tests/` passes
- [x] 4.2 `ruff format --check src/ tests/` passes
- [x] 4.3 `pip-audit -r requirements.txt` green
- [x] 4.4 Manual smoke:
  - `encyclopedia export --output /tmp/all.json`
  - `encyclopedia export sir --output /tmp/one.json`
  - `encyclopedia export sir seir --output /tmp/two.json`
  - `encyclopedia export sir nonexistent --output /tmp/partial.json` (warns, exports sir)
- [x] 4.5 Update `AGENTS.md` CLI agent instructions if needed
- [x] 4.6 Delete `src/scripts/export_to_json.py` and `src/scripts/import_from_json.py` (superseded by CLI commands)

## Verification Checklist

- [x] `encyclopedia export --output /tmp/all.json` exports every model (exit 0)
- [x] `encyclopedia export <NAME> --output /tmp/one.json` exits 0, file contains exactly one model
- [x] `encyclopedia export <A> <B> --output /tmp/two.json` exits 0, file contains exactly those two models
- [x] Non-existent names: warn, skip, export found ones, exit 0
- [x] `--format json` and `--format human` both work
- [x] Unit coverage ≥ 90%, integration coverage ≥ 70%
