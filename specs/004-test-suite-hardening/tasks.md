# TEST-004: Tasks

## Phase 0: Spec Definition

- [x] 0.1 Create `specs/004-test-suite-hardening/requirements.md` — test suite specification
- [x] 0.2 Create `specs/004-test-suite-hardening/design.md` — configuration and fixture design
- [x] 0.3 Create `specs/004-test-suite-hardening/tasks.md` — this file

## Phase 1: Strict pytest Configuration

- [x] 1.1 Update `pyproject.toml` `[tool.pytest.ini_options]`: `xfail_strict = true`, `filterwarnings = ["error"]`, `addopts` with `--strict-markers --strict-config -ra -v`, declared `markers`, `testpaths = ["tests"]` (`asyncio_mode` deferred — `pytest-asyncio` not installed; re-add when async tests exist)
- [x] 1.2 Verify `pytest` runs cleanly under strict config; `filterwarnings = ["error"]` introduces no new failures (308 passed, 0 errors)

## Phase 2: Coverage Enforcement

- [x] 2.1 Add `[tool.coverage.run]`: `source = ["src"]`, `branch = true`, `parallel = true`
- [x] 2.2 Add `[tool.coverage.report]`: `show_missing = true`, `fail_under = 90`, typing/abstract exclusions
- [x] 2.3 Verify `pytest --cov=src --cov-report=term-missing` enforces `fail_under = 90` locally (92.43% total, 308 passed)

## Phase 3: Extract Shared conftest Fixtures

- [x] 3.1 Create `tests/unit/conftest.py` with `temp_database` (autouse), `runner`, `parse_json_output`
- [x] 3.2 Remove duplicated `temp_database`/`runner` from the 11 unit test files
- [x] 3.3 Remove `sys.path.insert(...)` blocks once import resolution is confirmed
- [x] 3.4 Verify `tests/integration/conftest.py` remains the integration-layer fixture home (unchanged)
- [x] 3.5 Fix conftest teardown to re-bind `database_proxy` before dropping tables

## Phase 4: Fix Bare `pytest.raises` Assertions

- [x] 4.1 Add `match="..."` to every bare `pytest.raises(...)` across `tests/` (~71 occurrences)
- [x] 4.2 Verify zero bare `pytest.raises(...)` without `match=` remain

## Phase 5: Add Tests for Untested Source Modules

- [x] 5.1 Add `test_<module>_unit.py` for `domain/errors.py`, `domain/models/*.py` (9 files), `domain/repositories/*.py` (9 files), `domain/model_filters.py`
- [x] 5.2 Add `test_<module>_unit.py` for `application/use_cases/*.py` (6 files), `application/dtos/*.py` (8 files)
- [x] 5.3 Add `test_<module>_unit.py` for `infrastructure/mappers/mapper.py`, `gui/styles.py`
- [x] 5.4 Use factory fixtures with defaults; `parametrize` with `ids`; no conditionals inside parametrized tests
- [x] 5.5 Fix pre-existing Tk grab conflicts in GUI test `root` fixtures: replaced 6 per-file session-scoped `root` fixtures with one shared session-scoped `root` fixture in `tests/unit/conftest.py`, eliminating Tcl interpreter corruption ("tk.tcl couldn't be read" / "grab failed") when running all GUI tests together on Windows

## Phase 6: Coverage & Verification

- [x] 6.1 Verify every test is correctly categorized by behavior: unit tests must be isolated (no CLI subprocesses, no real file/database side effects beyond temp SQLite, no GUI toolkit initialization beyond a hidden Tk root); integration tests exercise end-to-end CLI commands via `CliRunner` against a real temporary SQLite database. No misplaced or ambiguous tests.
- [x] 6.2 Run full test suite; confirm coverage ≥ 90%
- [x] 6.3 Run `ruff check src/ tests/` and `ruff format --check src/ tests/`
- [x] 6.4 Final review

## Verification Checklist

- [x] `pytest` and `pytest tests/unit tests/integration` exit 0 with strict markers/config active (505 passed, 0 errors)
- [x] Every test is correctly categorized by behavior: unit tests must be isolated (no CLI subprocesses, no real file/database side effects beyond temp SQLite, no GUI toolkit initialization beyond a hidden Tk root); integration tests exercise end-to-end CLI commands via `CliRunner` against a real temporary SQLite database
- [x] `filterwarnings = ["error"]` introduces no new warning failures
- [x] `[tool.coverage.report] fail_under` enforced locally via `pytest --cov=src --cov-report=term-missing` (92.16% ≥ 90%)
- [x] `tests/unit/conftest.py` exists; 11 duplicate fixture blocks removed; no `sys.path.insert` remains in test files
- [x] Zero bare `pytest.raises(...)` without `match=` across `tests/`
- [x] Every `src/` module has a corresponding `test_<module>_unit.py` (flat mirror of `src/`)
- [x] Combined codebase coverage ≥ 90% (`fail_under = 90`)
- [x] `ruff check src/ tests/` and `ruff format --check src/ tests/` pass (162 files formatted)
