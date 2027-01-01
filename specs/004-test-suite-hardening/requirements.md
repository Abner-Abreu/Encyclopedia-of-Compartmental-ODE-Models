# TEST-004: Test Suite Hardening Specification

## Overview

Harden the project's pytest configuration to strict-by-default, add coverage enforcement, extract duplicated fixtures into shared conftest files, replace bare `pytest.raises` with `match=`, and add dedicated unit tests for source modules that currently have none, so `tests/` mirrors `src/` and meets the AGENTS.md coverage floor (unit ≥ 90%, integration ≥ 70%).

## Goals

- Make pytest fail fast on marker typos, config typos, unhandled warnings, and silently-passing xfail tests
- Enforce branch coverage with a ratcheting `fail_under` that never decreases
- Eliminate duplicated `temp_database`/`runner` fixtures across 11 unit test files via a shared `tests/unit/conftest.py`
- Ensure every `pytest.raises(...)` asserts on the error message/code via `match=`
- Add dedicated `test_<module>_unit.py` files for ~20 source modules with zero dedicated tests
- Keep `tests/unit` a flat mirror of `src/` (suite is well under 500 tests)
- Keep unit tests on temp SQLite files (not `:memory:`) to avoid Peewee re-init flakiness

## Non-Goals

- Restructuring `tests/` into layer subdirectories (`tests/unit/{domain,application,...}`) — premature at this scale
- Switching unit tests to in-memory SQLite — deferred due to Peewee re-init unreliability
- Modifying `pyproject.toml` "to make ruff pass" (ruff config stays untouched)

## Functional Requirements

| ID | Requirement | Priority |
| ---- | ------------- | ---------- |
| FR-01 | `pyproject.toml` `[tool.pytest.ini_options]` sets `xfail_strict = true`, `filterwarnings = ["error"]`, `addopts` with `--strict-markers --strict-config -ra -v`, declared `markers`, `testpaths = ["tests"]`, `asyncio_mode = "auto"` | P0 |
| FR-02 | `pyproject.toml` adds `[tool.coverage.run]` with `source = ["src"]`, `branch = true`, `parallel = true` | P0 |
| FR-03 | `pyproject.toml` adds `[tool.coverage.report]` with `show_missing = true`, `fail_under = 90`, exclusions for `if TYPE_CHECKING:`, `@overload`, `raise NotImplementedError`, `assert_never`, `...` | P0 |
| FR-04 | `tests/unit/conftest.py` provides shared `temp_database` (autouse), `runner`, and `parse_json_output` fixtures | P0 |
| FR-05 | The 11 unit test files that duplicated `temp_database`/`runner` remove those duplicated blocks | P0 |
| FR-06 | `sys.path.insert(...)` blocks removed from test files once import resolution is confirmed via conftest/rootdir | P1 |
| FR-07 | Every bare `pytest.raises(...)` includes `match="..."` asserting on error code or message | P0 |
| FR-08 | Every `src/` module has a corresponding `test_<module>_unit.py` (flat mirror of `src/`) | P0 |
| FR-09 | Unit coverage ≥ 90% and integration coverage ≥ 70% per AGENTS.md; combined codebase coverage enforced at `fail_under = 90` | P0 |
| FR-10 | `pytest` exits 0 under strict config; `filterwarnings = ["error"]` introduces no new failures | P0 |

## Constraints

- Python 3.14+ (consistent with project)
- No new dependencies
- `tests/unit` uses temp SQLite files (per AGENTS.md note on Peewee `:memory:` flakiness)
- Type hints required always; Google-style docstrings; PEP 8
- `ruff check src/ tests/` and `ruff format --check src/ tests/` must pass (AGENTS.md pre-commit requirement)
- Do not modify already-applied Peewee migrations; do not commit `.env`/secrets/PII

## Acceptance Criteria

- `pytest` and `pytest tests/unit tests/integration` exit 0 with strict markers/config active
- `filterwarnings = ["error"]` introduces no new warning failures
- `pytest --cov=src --cov-report=term-missing` enforces `fail_under = 80` locally
- `tests/unit/conftest.py` exists; 11 duplicate fixture blocks removed; no `sys.path.insert` remains in test files
- Zero bare `pytest.raises(...)` without `match=` across `tests/`
- Every `src/` module has a corresponding `test_<module>_unit.py`
- Unit coverage ≥ 90%, integration coverage ≥ 70%
- Combined codebase coverage ≥ 90% (`fail_under = 90`)
- `ruff check src/ tests/` and `ruff format --check src/ tests/` pass
