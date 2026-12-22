# Spec: 002 — Clean Architecture Refactor

## Problem Statement

The current codebase (`src/`) has accumulated severe architectural debt:

- **Global DB singleton** at import time (`database/database_config.py`) — filesystem I/O on import
- **No Repository pattern** — Peewee ORM calls scattered through all service classes
- **No Unit of Work** — ad-hoc `db.atomic()` inside `ServiceHandler`, partial commits on error
- **No Dependency Injection** — `ServiceHandler()` instantiated 6+ times independently across CLI commands, GUI dialogs, scripts
- **God facade** (`ServiceHandler`) mixing orchestration, validation, transaction control, and delegation
- **Exceptions as control flow** — get-or-create via bare `except Exception: create()`
- **DTOs coupled to ORM** — `from_entity` classmethods, set-literal bug in `ModelInfoDto.from_entity` builds sets instead of lists
- **No domain error taxonomy** — `ValueError` used for "not found", "duplicate", validation
- **Dead code** — `update()` placeholders in all services, deferred imports, monkeypatched tests

**Goal:** Refactor to Clean Architecture with three layers (`Domain`, `Application`, `Infrastructure`), a single composition root (`container.py`), and both UIs (CLI + GUI) consuming the same backend via DI.

## Scope

- **In scope:** All `src/` folders, all tests, `pyproject.toml`, `requirements.txt`, `AGENTS.md`
- **Out of scope:** `data/` files (read-only), `.opencode/`, `.github/` (already has CI), `docs/` (updated in final phase)

## Success Criteria

1. `pytest` passes (197 tests) with identical CLI JSON contract
2. `pip-audit` clean
3. `ruff check src/ tests/` passes
4. `import peewee` fails in `domain/` and `application/` (enforced by test)
5. Both CLI and GUI inject the same use cases from `container.py`
6. `grep ServiceHandler src/` → 0 hits
7. `grep from_entity application/dtos/` → 0 hits
8. `grep "db.atomic()" src/application/` → 0 hits (only in infrastructure)
9. Unit coverage ≥90%, integration coverage ≥70%
10. `pip-audit` clean
