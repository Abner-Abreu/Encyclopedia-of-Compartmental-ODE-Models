# Spec: 002 — Clean Architecture Refactor

## Target Architecture

```
src/
├── domain/                      # ZERO I/O, pure Python
│   ├── errors.py                # NotFoundError, DuplicateError, ValidationAppError
│   ├── models/                  # Domain entities (frozen dataclasses)
│   └── repositories/            # Abstract interfaces (typing.Protocol)
│       ├── base.py              # Repository[T] — add/get/list/remove
│       ├── model_repository.py  # + find_filtered(), get_full()
│       ├── article_repository.py
│       ├── param_repository.py
│       ├── compartment_repository.py
│       ├── situation_repository.py
│       ├── data_repository.py
│       ├── model_compartment_repository.py
│       └── model_param_repository.py
│
├── application/                 # Use cases — depend only on domain/
│   ├── dtos/                    # <-- DTOs HERE (use case input/output)
│   │   ├── model_dto.py
│   │   ├── model_info_dto.py
│   │   ├── article_dto.py
│   │   ├── param_dto.py
│   │   ├── compartment_dto.py
│   │   ├── situation_dto.py
│   │   └── data_dto.py
│   ├── use_cases/               # One class per use case
│   │   ├── create_model.py      # CreateModelUseCase
│   │   ├── delete_model.py      # DeleteModelUseCase
│   │   ├── list_models.py       # ListModelsUseCase
│   │   ├── get_model_details.py # GetModelDetailsUseCase
│   │   ├── import_models.py     # ImportModelsUseCase
│   │   └── export_models.py     # ExportModelsUseCase
│   └── unit_of_work.py          # AbstractUnitOfWork protocol (commit/rollback)
│
├── infrastructure/              # I/O implementations
│   └── database/
│       ├── config.py            # Database factory (no import-time side effects)
│       ├── tables.py            # Peewee models (moved from database/)
│       ├── unit_of_work.py      # SqliteUnitOfWork (peewee atomic)
│       ├── repositories/        # PeeweeRepository implements domain protocols
│       │   ├── base.py
│       │   ├── model_repository.py
│       │   ├── article_repository.py
│       │   ├── param_repository.py
│       │   ├── compartment_repository.py
│       │   ├── situation_repository.py
│       │   ├── data_repository.py
│       │   ├── model_compartment_repository.py
│       │   └── model_param_repository.py
│       └── mappers/              # <-- MAPPERS HERE
│           ├── model_mapper.py    # entity ↔ dto
│           ├── article_mapper.py
│           ├── param_mapper.py
│           ├── compartment_mapper.py
│           ├── situation_mapper.py
│           └── data_mapper.py
│
├── cli/                         # Presentation — gets use cases injected
├── gui/                         # Presentation — gets use cases injected
├── container.py                 # Composition root: the ONLY place things are built
└── main.py                      # Wires container → CLI/GUI
```

## Dependency Rule

```
cli/gui  →  application  →  domain  ←  infrastructure
                ↑                           ↑
                | implements                  |
                +-----------------------------+
```

- **Domain** = pure Python, zero I/O, zero Peewee imports
- **Application** = use cases + Unit of Work protocol; knows only Domain
- **Infrastructure** = Peewee tables, repository implementations, SqliteUnitOfWork; implements Domain interfaces
- **Presentation (CLI/GUI)** = only knows Application (use cases injected)

## Key Interfaces

```python
# domain/repositories/base.py
from typing import Protocol, TypeVar, Sequence

T = TypeVar("T")


class Repository(Protocol[T]):
    def add(self, entity: T) -> T: ...
    def get(self, id: str) -> T: ...
    def list_all(self) -> Sequence[T]: ...
    def remove(self, id: str) -> None: ...
    def exists(self, id: str) -> bool: ...


# domain/repositories/model_repository.py
class ModelRepository(Repository[Model]):
    def find_filtered(self, filters: FiltersDto) -> Sequence[Model]: ...
    def get_full(self, name: str) -> ModelInfo: ...  # assembles full aggregate
```

```python
# application/unit_of_work.py
class AbstractUnitOfWork(Protocol):
    models: ModelRepository
    articles: ArticleRepository
    params: ParamRepository
    compartments: CompartmentRepository
    situations: SituationRepository
    data: DataRepository
    model_compartments: ModelCompartmentRepository
    model_params: ModelParamRepository

    def __enter__(self) -> Self: ...
    def __exit__(self, *args) -> None: ...
    def commit(self) -> None: ...
    def rollback(self) -> None: ...
```

```python
# application/use_cases/create_model.py
class CreateModelUseCase:
    def __init__(self, uow: AbstractUnitOfWork):
        self.uow = uow

    def execute(self, model_info: ModelInfoDto) -> Result[bool, ApplicationError]:
        if not is_valid_model_info(model_info):
            return Err(ValidationError(...))

        with self.uow as uow:
            article = uow.articles.get_or_create(model_info.article)
            situation = uow.situations.get_or_create(model_info.situation)
            data = uow.data.get_or_create(model_info.data) if model_info.data else None

            model = Model(
                name=model_info.name,
                article=article.name,
                situation=situation.name,
                data=data.name if data else None,
            )
            uow.models.add(model)

            for comp in model_info.compartments:
                compartment = uow.compartments.get_or_create(comp.name)
                uow.model_compartments.add(
                    ModelCompartment(
                        model=model.name, compartment=compartment.name, expression=comp.expression
                    )
                )

            for par in model_info.params:
                param = uow.params.get_or_create(par.name)
                uow.model_params.add(
                    ModelParam(
                        model=model.name,
                        param=param.name,
                        linear=par.linear,
                        symbol=par.symbol,
                        meaning=par.meaning,
                        min_value=par.min_value,
                        max_value=par.max_value,
                    )
                )

            uow.commit()
        return Ok(True)
```

## Composition Root (`container.py`)

```python
# src/container.py
from dataclasses import dataclass
from pathlib import Path
from application.use_cases import (
    CreateModelUseCase,
    ListModelsUseCase,
    GetModelDetailsUseCase,
    DeleteModelUseCase,
    ImportModelsUseCase,
    ExportModelsUseCase,
)
from infrastructure.database import create_database, SqliteUnitOfWork
from infrastructure.database.repositories import (
    SqliteModelRepository,
    SqliteArticleRepository,
    SqliteParamRepository,
    SqliteCompartmentRepository,
    SqliteSituationRepository,
    SqliteDataRepository,
    SqliteModelCompartmentRepository,
    SqliteModelParamRepository,
)


@dataclass(frozen=True)
class Container:
    create_model: CreateModelUseCase
    list_models: ListModelsUseCase
    get_model_details: GetModelDetailsUseCase
    delete_model: DeleteModelUseCase
    import_models: ImportModelsUseCase
    export_models: ExportModelsUseCase


def build_container(db_path: Path | None = None) -> Container:
    database = create_database(db_path)
    uow = SqliteUnitOfWork(database)

    # Repositories bound to this UoW
    models = SqliteModelRepository(uow)
    articles = SqliteArticleRepository(uow)
    params = SqliteParamRepository(uow)
    compartments = SqliteCompartmentRepository(uow)
    situations = SqliteSituationRepository(uow)
    data = SqliteDataRepository(uow)
    model_compartments = SqliteModelCompartmentRepository(uow)
    model_params = SqliteModelParamRepository(uow)

    return Container(
        create_model=CreateModelUseCase(uow),
        list_models=ListModelsUseCase(uow),
        get_model_details=GetModelDetailsUseCase(uow),
        delete_model=DeleteModelUseCase(uow),
        import_models=ImportModelsUseCase(uow),
        export_models=ExportModelsUseCase(uow),
    )
```

## Entry Points

```python
# src/main.py (GUI)
from container import build_container
from gui.app import App


def main():
    container = build_container()
    root = tk.Tk()
    app = App(root, container)  # Tkinter gets use cases
    root.mainloop()


# src/cli/main.py (CLI)
from container import build_container


@click.group()
@click.option("--db-path", type=click.Path(path_type=Path))
@click.pass_context
def cli(ctx, db_path):
    container = build_container(db_path)
    ctx.obj = container
```

## Data Flow

```
CLI/GUI → Use Case.execute(dto) → UoW (__enter__) → Repositories → Peewee
                                                         ↓
                                          Commit/Rollback (__exit__)
                                                         ↓
                                              DTO → Mapper → DTO → CLI/GUI
```

## Changes from Current Structure

| Current | Target | Rationale |
| --------- | -------- | ----------- |
| `src/database/` → `infrastructure/database/tables.py` | Move ORM models out of domain reach | Prevent accidental domain imports |
| `src/services/` → `application/use_cases/` | One class per use case | SRP, testability |
| `src/database/` (shim) → deleted after Phase 2 | Remove import-time side effects | Kill global DB singleton |
| `src/dtos/*` → pure dataclasses + `mappers/` | Remove `from_entity` | Decouple DTOs from ORM |
| `ServiceHandler` → 6 use case classes | One class per operation | SRP, DI testability |
| `container.py` + DI in `main.py`/`cli/main.py` | Single composition root | Only place things are built |
