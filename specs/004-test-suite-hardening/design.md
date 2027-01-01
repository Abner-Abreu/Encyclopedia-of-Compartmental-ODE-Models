# 004-test-suite-hardening: Design Document

## Configuration Changes (`pyproject.toml`)

### `[tool.pytest.ini_options]`

- `testpaths = ["tests"]` — single root for faster collection
- `xfail_strict = true` — unexpectedly passing xfail tests fail the build
- `filterwarnings = ["error"]` — turns warnings into errors; targeted module-specific ignores only for known upstream issues that cannot be controlled
- `addopts = ["--strict-markers", "--strict-config", "-ra", "-v"]` — strict markers, strict config, report skipped/xfailed, verbose
- `markers = ["slow: ...", "network: ...", "integration: ..."]` — declared even if unused today to document intent
- `asyncio_mode = "auto"` — auto-detect `async def test_*` without decorators

### `[tool.coverage.run]`

- `source = ["src"]`
- `branch = true` — line coverage misses untested else paths
- `parallel = true`

### `[tool.coverage.report]`

- `show_missing = true`
- `fail_under = 90` — ratchet starting point; raise as coverage improves, never lower. Combined codebase coverage enforced at 90% without separating unit vs integration test types.
- `exclude_also = ["if TYPE_CHECKING:", "@overload", "raise NotImplementedError", "assert_never", "\\.\\.\\."]`

## Shared Fixtures (`tests/unit/conftest.py`)

Extract the ~70-line `temp_database` autouse fixture (temp SQLite file + Peewee `database_proxy` re-init + table create/drop) and the `runner` fixture (`CliRunner`) plus the `parse_json_output` helper into `tests/unit/conftest.py`. Fixtures flow downward to all unit tests below. Remove the duplicated copies from the 11 unit test files.

Keep `tests/integration/conftest.py` as the integration-layer fixture home (unchanged).

## `pytest.raises` Hardening

Add `match="..."` to every bare `pytest.raises(...)` (~71 occurrences across unit and integration test files). Each `match=` asserts on the error code or message so a test cannot pass when the wrong error is raised for the wrong reason. The existing `match=` in `tests/unit/test_infrastructure_unit_of_work_unit.py:111` (`match="Unit of Work rollback requested"`) is the model to copy.

## Missing Module Tests (flat mirror of `src/`)

Add dedicated `test_<module>_unit.py` files for source modules with zero dedicated tests:

- `domain/errors.py`
- `domain/models/*.py` (9 files: article, compartment, data, model, model_compartment, model_info, model_param, param, situation)
- `domain/repositories/*.py` (9 files) + `domain/model_filters.py`
- `application/use_cases/*.py` (6 files)
- `application/dtos/*.py` (8 files)
- `infrastructure/mappers/mapper.py`
- `gui/styles.py`

Use factory fixtures with defaults; `parametrize` with `ids` and expected values in parameters; no conditionals inside parametrized tests.

## Testing Strategy

- Unit tests: `tests/unit/test_<module>_unit.py` (temp SQLite)
- Integration tests: `tests/integration/test_cli_*.py` (temp SQLite fixtures via `conftest.py`)
- Every `pytest.raises` uses `match=`; parametrized tests use `ids`
