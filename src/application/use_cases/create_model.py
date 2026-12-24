"""Use case: create a complete model with all related entities.

Executes the ``create_complete`` flow inside a single Unit of Work
transaction so that a partial failure never leaves orphaned rows behind.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from domain.unit_of_work import AbstractUnitOfWork
    from dtos import ModelInfoDto

from domain.models.article import Article as DomainArticle
from domain.models.compartment import Compartment as DomainCompartment
from domain.models.data import Data as DomainData
from domain.models.model import Model as DomainModel
from domain.models.model_compartment import (
    ModelCompartment as DomainModelCompartment,
)
from domain.models.model_param import ModelParam as DomainModelParam
from domain.models.param import Param as DomainParam
from domain.models.situation import Situation as DomainSituation
from services.validation_services import ValidationService


class CreateModelUseCase:
    """Creates a complete model together with all of its related entities.

    Orchestrates the creation of a model and its article, situation,
    optional data, compartments and parameters within a single transaction
    managed by the Unit of Work.  Related entities are created with a
    ``get_or_create`` pattern: if an article, situation, compartment,
    parameter or data entry with the same name already exists it is reused;
    otherwise it is created.

    Args:
        uow: The Unit of Work providing repositories bound to a transaction.

    Raises:
        ValidationError: If the input fails validation (no transaction is
            started).
        DuplicateError: If a model with the same name already exists.  The
            transaction is rolled back, leaving no partial rows behind.
    """

    def __init__(self, uow: AbstractUnitOfWork) -> None:
        self.uow = uow

    def execute(self, model_info: ModelInfoDto) -> bool:
        """Create a complete model from ``model_info``.

        Args:
            model_info: The full model information to persist.

        Returns:
            ``True`` when the model was created, ``False`` when validation
            failed.

        Raises:
            DuplicateError: if a model with the same name already exists.
        """
        validation_service = ValidationService()
        validation_errors = validation_service.is_valid_model_info(model_info)
        if validation_errors:
            return False

        with self.uow as uow:
            article = uow.articles.get_or_create(
                DomainArticle(
                    name=model_info.article.name,
                    author=model_info.article.author,
                    date=model_info.article.date,
                )
            )
            situation = uow.situations.get_or_create(
                DomainSituation(
                    name=model_info.situation.name,
                    description=model_info.situation.description,
                )
            )

            data: DomainData | None = None
            if model_info.data is not None:
                data = uow.data.get_or_create(
                    DomainData(
                        name=model_info.data.name,
                        place=model_info.data.place,
                        date=model_info.data.date,
                        source=model_info.data.source,
                    )
                )

            model = DomainModel(
                name=model_info.name,
                situation=situation.name,
                article=article.name,
                data=data.name if data is not None else None,
            )
            # Raises DuplicateError when the model already exists; the
            # Unit of Work rolls back the entire transaction.
            uow.models.add(model)

            for comp in model_info.compartments:
                compartment = uow.compartments.get_or_create(DomainCompartment(name=comp.name))
                uow.model_compartments.add(
                    DomainModelCompartment(
                        model=model.name,
                        compartment=compartment.name,
                        expression=comp.expression,
                    )
                )

            for par in model_info.params:
                param = uow.params.get_or_create(DomainParam(name=par.name))
                uow.model_params.add(
                    DomainModelParam(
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
        return True
