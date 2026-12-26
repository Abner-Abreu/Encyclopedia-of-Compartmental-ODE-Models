"""Use case: create a complete model with all related entities.

Executes the ``create_complete`` flow inside a single Unit of Work
transaction so that a partial failure never leaves orphaned rows behind.
"""

from datetime import date
from typing import TYPE_CHECKING

from domain.errors import ValidationError as DomainValidationError

if TYPE_CHECKING:
    from application.dtos import ModelInfoDto
    from domain.unit_of_work import AbstractUnitOfWork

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

MIN_NAME_SIZE = 8
MAX_NAME_SIZE = 100


def _validate_name(name: str | None, field: str) -> list[DomainValidationError]:
    """Validate a single name field against length requirements."""
    errors: list[DomainValidationError] = []
    if name is None or not name:
        errors.append(DomainValidationError(f"{field} can't be empty", error_code="MISSING_NAME"))
        return errors
    if len(name) > MAX_NAME_SIZE:
        errors.append(
            DomainValidationError(
                f"Invalid {field} {name}: It must contain at most {MAX_NAME_SIZE} characters",
                error_code="NAME_TOO_LONG",
            )
        )
    if len(name) < MIN_NAME_SIZE:
        errors.append(
            DomainValidationError(
                f"Invalid {field} {name}: it must contain at least {MIN_NAME_SIZE} characters",
                error_code="NAME_TOO_SHORT",
            )
        )
    return errors


def _validate_date(value: date | None, field: str) -> list[DomainValidationError]:
    """Validate a date field against business rules (not in the future)."""
    errors: list[DomainValidationError] = []
    if value is None:
        errors.append(DomainValidationError(f"{field} can't be empty", error_code="MISSING_DATE"))
        return errors
    if value > date.today():
        errors.append(
            DomainValidationError(
                f"Invalid {field} {value}: date can't be in the future",
                error_code="INVALID_DATE",
            )
        )
    return errors


def is_valid_model_info(model_info: ModelInfoDto) -> list[DomainValidationError]:
    """Validate all fields within a ``ModelInfoDto``.

    Returns a list of :class:`~domain.errors.ValidationError` objects
    (empty when valid).
    """
    errors: list[DomainValidationError] = []
    errors.extend(_validate_name(model_info.name, "Model Name"))
    errors.extend(_validate_name(model_info.situation.name, "Situation Name"))
    errors.extend(_validate_name(model_info.article.name, "Article Name"))
    errors.extend(_validate_name(model_info.article.author, "Article Author"))
    errors.extend(_validate_date(model_info.article.date, "Article Date"))

    if model_info.data is not None:
        errors.extend(_validate_name(model_info.data.name, "Data Name"))
        errors.extend(_validate_date(model_info.data.date, "Data Date"))
    else:
        for comp in model_info.compartments:
            errors.extend(_validate_name(comp.name, "Compartment Name"))
        for param in model_info.params:
            errors.extend(_validate_name(param.name, "Param Name"))
            if (
                param.min_value is not None
                and param.max_value is not None
                and param.min_value > param.max_value
            ):
                errors.append(
                    DomainValidationError(
                        f"Invalid bounds for parameter '{param.name}': "
                        f"min_value ({param.min_value}) cannot exceed "
                        f"max_value ({param.max_value})",
                        error_code="INVALID_BOUNDS",
                    )
                )
    return errors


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
        validation_errors = is_valid_model_info(model_info)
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
