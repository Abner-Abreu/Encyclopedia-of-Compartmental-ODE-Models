"""Rollback test for the Unit of Work.

Verifies that a failed
:class:`~application.use_cases.create_model.CreateModelUseCase` execute
leaves no partial rows behind (rollback via
:class:`~infrastructure.database.unit_of_work.SqliteUnitOfWork`).
"""

import contextlib
import os
import sys
import tempfile
from datetime import date
from pathlib import Path

import pytest

# Ensure src/ is importable (mirrors tests/integration/conftest.py).
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from application.dtos import (
    ArticleDto,
    CompartmentDto,
    ModelInfoDto,
    ParamInfoDto,
    SituationDto,
)
from application.use_cases.create_model import CreateModelUseCase
from domain.errors import DuplicateError
from infrastructure.database.config import create_database
from infrastructure.database.tables import (
    Article,
    Compartment,
    Data,
    Model,
    ModelCompartment,
    ModelParam,
    Param,
    Situation,
    database_proxy,
)
from infrastructure.database.unit_of_work import SqliteUnitOfWork

TABLES = [
    Model,
    Compartment,
    Param,
    Article,
    Situation,
    Data,
    ModelCompartment,
    ModelParam,
]


@pytest.fixture
def database():
    """Temporary SQLite database with all tables created."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    test_db = create_database(path)
    database_proxy.initialize(test_db)

    test_db.connect()
    test_db.create_tables(TABLES)
    try:
        yield test_db
    finally:
        test_db.drop_tables(TABLES)
        test_db.close()
        with contextlib.suppress(OSError):
            os.unlink(path)


def test_rollback_failed_create_leaves_zero_rows(database):
    """A failed create rolls back every row created during the transaction.

    A duplicate model name forces :meth:`SqliteModelRepository.add` to raise
    :class:`~domain.errors.DuplicateError` part-way through the transaction.
    The article and situation that were created earlier in the same
    transaction must be rolled back, verified via direct Peewee queries.
    """
    # Pre-existing model whose article/situation are distinct references.
    Article.create(name="ref_article", author="Ref Author", date=date(2024, 1, 1))
    Situation.create(name="ref_situation", description="ref")
    Model.create(
        name="existing_model",
        article="ref_article",
        situation="ref_situation",
        data=None,
    )

    uow = SqliteUnitOfWork(database)
    use_case = CreateModelUseCase(uow)

    model_info = ModelInfoDto(
        name="existing_model",  # duplicate -> must fail and roll back
        compartments=[CompartmentDto(name="comp_alpha", expression="dx")],
        params=[
            ParamInfoDto(
                name="param_alpha",
                linear=True,
                symbol="k",
                meaning="rate",
            )
        ],
        situation=SituationDto(name="new_situation", description="new"),
        article=ArticleDto(name="new_article", author="New Author", date=date(2024, 1, 1)),
        data=None,
    )

    with pytest.raises(DuplicateError, match="already exists"):
        use_case.execute(model_info)

    # The new article and situation were created during the failed
    # transaction and must have been rolled back.
    assert Article.select().where(Article.name == "new_article").count() == 0
    assert Situation.select().where(Situation.name == "new_situation").count() == 0
    # Junction rows for the failed model must also be gone.
    assert ModelCompartment.select().where(ModelCompartment.model == "existing_model").count() == 0
    assert ModelParam.select().where(ModelParam.model == "existing_model").count() == 0
    # The pre-existing model is untouched.
    assert Model.select().where(Model.name == "existing_model").count() == 1
