"""Abstract Unit of Work protocol.

Defines the transaction boundary contract used by application use cases.
Lives in the domain layer and knows nothing about Peewee or any other
persistence technology.

Concrete implementations live in the infrastructure layer (see
:class:`infrastructure.database.unit_of_work.SqliteUnitOfWork`).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from typing import Self

    from domain.repositories import (
        ArticleRepository,
        CompartmentRepository,
        DataRepository,
        ModelCompartmentRepository,
        ModelParamRepository,
        ModelRepository,
        ParamRepository,
        SituationRepository,
    )


class AbstractUnitOfWork(Protocol):
    """Unit of Work abstraction.

    Coordinates multiple repositories within a single transaction.  All
    repository attributes are typed as the domain repository protocols so
    that use cases never depend on a concrete persistence technology.

    Attributes:
        models: Repository for :class:`~domain.models.model.Model`.
        articles: Repository for :class:`~domain.models.article.Article`.
        params: Repository for :class:`~domain.models.param.Param`.
        compartments: Repository for
            :class:`~domain.models.compartment.Compartment`.
        situations: Repository for :class:`~domain.models.situation.Situation`.
        data: Repository for :class:`~domain.models.data.Data`.
        model_compartments: Repository for
            :class:`~domain.models.model_compartment.ModelCompartment`.
        model_params: Repository for :class:`~domain.models.model_param.ModelParam`.
    """

    models: ModelRepository
    articles: ArticleRepository
    params: ParamRepository
    compartments: CompartmentRepository
    situations: SituationRepository
    data: DataRepository
    model_compartments: ModelCompartmentRepository
    model_params: ModelParamRepository

    def __enter__(self) -> Self: ...
    def __exit__(self, *args: object) -> None: ...
    def commit(self) -> None: ...
    def rollback(self) -> None: ...
