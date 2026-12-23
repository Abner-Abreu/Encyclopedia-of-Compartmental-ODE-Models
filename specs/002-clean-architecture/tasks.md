# Spec: 002 — Clean Architecture Refactor

## Phase 0: Safety Net (no behavior change)

- [x] 0.1 Add characterization test: run full suite and save current CLI JSON output snapshots (meta/data/errors, exit codes 0/1/2/3) — these are already covered by 197 existing tests; verify all pass untouched
- [x] 0.2 Pin current DB schema: add test that `create_tables` on fresh DB matches `data/` round-trip export/import
- [x] 0.3 Verify `pytest + ruff + pip-audit` all green as baseline

**DoD:** `pytest` green (197 tests); `ruff check src/ tests/` clean; `pip-audit` clean; no src changes

---

## Phase 1: Domain Errors + Naming Hygiene

- [x] 1.1 Create `src/domain/errors.py`: `NotFoundError`, `DuplicateError`, `ValidationError` (with error codes)
- [x] 1.2 Replace all `raise ValueError("not found")` → `raise NotFoundError(...)` across services
- [x] 1.3 Replace `IntegrityError` wrapping → `raise DuplicateError(...)` in create methods
- [x] 1.4 Rename: `IsValidName → is_valid_name`, `IsValidModelInfo → is_valid_model_info`, `IsValidDate → is_valid_date`; `clc → cls`, `modelCompartment → model_compartment`, `all_lineal → all_linear`
- [x] 1.5 Change validation from `bool` + logging → returns `list[ValidationError]`
- [x] 1.6 Update all tests affected by exception/error changes

**DoD:** Tests updated, green; `ruff` clean; `pytest` 197 passed; no Peewee imports in `domain/`

---

## Phase 2: Repository Protocols + Domain Entities + ORM Move Out of Domain Reach

- [ ] 2.1 Create `src/domain/repositories/base.py`: `Repository[T]` protocol (`add`, `get`, `list_all`, `remove`, `exists`)
- [ ] 2.2 Create `src/domain/repositories/model_repository.py`: `ModelRepository` extending base + `find_filtered`, `get_full`
- [ ] 2.3 Create analogous repository protocols for Article, Param, Compartment, Situation, Data, ModelCompartment, ModelParam
- [ ] 2.4 Create `src/domain/models/` with pure frozen dataclass entities for all domain concepts (Model, Article, Param, Compartment, Situation, Data, ModelCompartment, ModelParam)
- [ ] 2.5 Move Peewee table classes from `src/database/*.py` → `src/infrastructure/database/tables.py`
- [ ] 2.6 Create `src/infrastructure/database/config.py`: `create_database(path) → Database` factory; kill import-time `mkdir`/singleton
- [ ] 2.7 Keep `src/database/__init__.py` as thin re-export shim (temporary) for gradual migration
- [ ] 2.8 Add test: `assert "peewee" not in sys.modules["domain"]` (enforce no Peewee in domain)
- [ ] 2.9 Update all imports in services to use shim temporarily

**DoD:** `domain/` imports no Peewee (enforced by test); all tests green; `ruff` clean

---

## Phase 3: Peewee Repository Implementations

- [ ] 3.1 Create `src/infrastructure/database/repositories/base.py`: `SqliteRepository[T]` implementing `Repository[T]`
- [ ] 3.2 Implement `SqliteModelRepository` — move all query/filter logic (`to_list` filters, `get_all` assembly) from `ModelService`
- [ ] 3.3 Implement `SqliteArticleRepository`, `SqliteParamRepository`, `SqliteCompartmentRepository`, `SqliteSituationRepository`, `SqliteDataRepository`
- [ ] 3.4 Implement `SqliteModelCompartmentRepository`, `SqliteModelParamRepository` (junction tables)
- [ ] 3.5 Move query/filter logic (`to_list` filters, `get_all` assembly) out of services into repositories
- [ ] 3.5 Delete ORM calls from services; services become thin delegation or deleted
- [ ] 3.6 Verify no ORM usage outside `infrastructure/` (`grep -r "peewee\|Model\.select\|Model\.get_by_id" src/ --include="*.py" | grep -v infrastructure | grep -v test`)

**DoD:** All ORM usage greppable to `infrastructure/` only; all tests green; `ruff` clean

---

## Phase 4: Unit of Work

- [ ] 4.1 Create `src/domain/unit_of_work.py`: `AbstractUnitOfWork` protocol (`__enter__`, `__exit__`, `commit`, `rollback`, repo attributes typed as repository protocols)
- [ ] 4.2 Create `src/application/unit_of_work.py` re-exporting the protocol (or use `domain.unit_of_work` directly in use cases)
- [ ] 4.3 Implement `SqliteUnitOfWork` in `infrastructure/database/unit_of_work.py`: wraps `peewee.atomic()`, instantiates repositories bound to the transaction, exposes repo attributes
- [ ] 4.4 Rewrite `create_complete` → `CreateModelUseCase.execute(dto)`: uses `uow.articles.get_or_create()`, `uow.situations.get_or_create()`, etc.; `DuplicateError` instead of `except Exception`
- [ ] 4.5 Add rollback test: failed create leaves zero rows (verify via direct DB query after failed `execute`)
- [ ] 4.6 Delete `db.atomic()` from all other use cases (they use `with uow:`)

**DoD:** Rollback test passes; no `db.atomic()` outside `infrastructure/`; all tests green

---

## Phase 5: Use Cases Replace ServiceHandler

- [ ] 5.1 Create `src/application/use_cases/create_model.py`: `CreateModelUseCase` (from Phase 4)
- [ ] 5.2 Create `src/application/use_cases/list_models.py`: `ListModelsUseCase`
- [ ] 5.3 Create `src/application/use_cases/get_model_details.py`: `GetModelDetailsUseCase`
- [ ] 5.4 Create `src/application/use_cases/delete_model.py`: `DeleteModelUseCase`
- [ ] 5.5 Create `src/application/use_cases/import_models.py`: `ImportModelsUseCase` (replaces `scripts/import_from_json.JsonImporter`)
- [ ] 5.6 Create `src/application/use_cases/export_models.py`: `ExportModelsUseCase` (replaces `scripts/export_to_json.JsonExporter`)
- [ ] 5.7 Delete `src/services/service_handler.py`, `src/services/base_services.py`, `src/services/validation_services.py`
- [ ] 5.8 Thin remaining services (`article_services.py`, etc.) to pure delegation to repositories or delete if unused

**DoD:** `grep -r ServiceHandler src/` → 0 hits; all tests green

---

## Phase 6: DI Composition Root + GUI/CLI Rewiring

- [ ] 6.1 Create `src/container.py`: `build_container(db_path)` → `Container` with all 6 use cases; `SqliteUnitOfWork` with bound repositories
- [ ] 6.2 Update `src/main.py` (GUI): `container = build_container(); App(root, container)`
- [ ] 6.3 Update `src/cli/main.py` (CLI): `container = build_container(db_path); ctx.obj = container`
- [ ] 6.4 Remove all deferred imports in `cli/commands/*` (use cases injected via `ctx.obj`)
- [ ] 6.5 Update `src/scripts/import_from_json.py` and `export_to_json.py` to use container
- [ ] 6.6 Remove all `ServiceHandler()` construction from CLI commands, GUI dialogs, scripts
- [ ] 6.7 Add `--db-path` CLI flag flows through container (testability)

**DoD:** `grep ServiceHandler src/` → 0 hits; no deferred imports in CLI; tests construct container with in-memory DB — no monkeypatching

---

## Phase 7: DTO/Mapper Cleanup

- [ ] 7.1 Move DTOs to `src/application/dtos/` (pure dataclasses, no `from_entity`, no ORM imports)
- [ ] 7.2 Create `src/infrastructure/mappers/` with `to_dto(entity)` functions for each DTO
- [ ] 7.3 Fix set-literal bug in `ModelInfoDto.from_entity` (currently builds **sets** `{...}` losing order/duplicates — real latent bug)
- [ ] 7.4 Ensure `application/dtos/` imports nothing from `database/` or `mappers/`
- [ ] 7.5 Update all callers (use cases, CLI, GUI) to use mappers

**DoD:** `application/dtos/` imports nothing from `database/` or `mappers/`; bug fixed; `ruff` clean

---

## Phase 8: Cleanup, Docs & Final Verification

- [ ] 8.1 Delete dead `update()` placeholders in all services
- [ ] 8.2 Remove `src/database/` shim after all imports migrated
- [ ] 8.3 Update `AGENTS.md` architecture section + `README.md` project structure
- [ ] 8.4 Update `docs/cli_usage.md`, `docs/cli_ai_agent.md` if needed
- [ ] 8.5 Run full verification:
  - [ ] `pytest` — 197 passed
  - [ ] `ruff check src/ tests/` clean
  - [ ] `pip-audit` clean
  - [ ] Coverage: unit ≥90%, integration ≥70%
  - [ ] CLI JSON contract unchanged (197 tests = contract)
  - [ ] `pip install -e .` + `encyclopedia --help` works

**DoD:** All checks green; docs updated; branch ready for PR
