"""Composition root: the only place application objects are built.

``build_container`` creates a :class:`Container` holding all six use cases,
each backed by a single :class:`~infrastructure.database.unit_of_work.SqliteUnitOfWork`
bound to the given database path (or an in-memory database when ``None``).

This is the single place where domain repositories, infrastructure
implementations, and application use cases are wired together.  Both the
CLI and the GUI obtain their use cases from here via dependency injection.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

from application.use_cases import (
    CreateModelUseCase,
    DeleteModelUseCase,
    ExportModelsUseCase,
    GetModelDetailsUseCase,
    ImportModelsUseCase,
    ListModelsUseCase,
)
from infrastructure.database.config import create_database
from infrastructure.database.unit_of_work import SqliteUnitOfWork


@dataclass(frozen=True)
class Container:
    """Holds all application use cases, ready for injection.

    Attributes:
        create_model: :class:`~application.use_cases.create_model.CreateModelUseCase`
        list_models: :class:`~application.use_cases.list_models.ListModelsUseCase`
        get_model_details: :class:`~application.use_cases.get_model_details.GetModelDetailsUseCase`
        delete_model: :class:`~application.use_cases.delete_model.DeleteModelUseCase`
        import_models: :class:`~application.use_cases.import_models.ImportModelsUseCase`
        export_models: :class:`~application.use_cases.export_models.ExportModelsUseCase`
    """

    create_model: CreateModelUseCase
    list_models: ListModelsUseCase
    get_model_details: GetModelDetailsUseCase
    delete_model: DeleteModelUseCase
    import_models: ImportModelsUseCase
    export_models: ExportModelsUseCase


def build_container(db_path: Path | str | None = None) -> Container:
    """Build a :class:`Container` with all use cases wired to a UoW.

    Args:
        db_path: Path to the SQLite database file.  When ``None`` an
            in-memory database is used (useful for tests).

    Returns:
        A :class:`Container` with all six use cases, each backed by the
        same :class:`~infrastructure.database.unit_of_work.SqliteUnitOfWork`.
    """
    database = create_database(db_path)
    uow = SqliteUnitOfWork(database)

    return Container(
        create_model=CreateModelUseCase(uow),
        list_models=ListModelsUseCase(uow),
        get_model_details=GetModelDetailsUseCase(uow),
        delete_model=DeleteModelUseCase(uow),
        import_models=ImportModelsUseCase(uow),
        export_models=ExportModelsUseCase(uow),
    )
