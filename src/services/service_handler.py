"""Orchestrates the creation of complete models with all related entities.

This service acts as a facade that coordinates multiple specialized
services to create a complete model with all its associated data
in a single operation.

All persistence is delegated to repositories; this handler contains
no direct Peewee table calls (those live in the infrastructure layer).
Transaction management via ``db.atomic()`` is retained here temporarily
and will be replaced by the Unit of Work in Phase 6.
"""

import logging
from typing import TYPE_CHECKING

from database import db
from domain.errors import DuplicateError, NotFoundError

if TYPE_CHECKING:
    from dtos import FiltersDto, ModelInfoDto

from .article_services import ArticleService
from .compartment_services import CompartmentService
from .data_services import DataService
from .model_services import ModelService
from .param_services import ParamService
from .situation_services import SituationService
from .validation_services import ValidationService

logger = logging.getLogger(__name__)


class ServiceHandler:
    """Orchestrates the creation of complete models with all related entities.

    This service acts as a facade that coordinates multiple specialized
    services to create a complete model with all its associated data
    in a single operation. It handles the creation of:
        - The model itself
        - Its associated article (creates if not exists)
        - Its associated situation (creates if not exists)
        - Its associated data (creates if not exists, optional)
        - All compartments (creates each if not exists)
        - All parameters (creates each if not exists)

    The ServiceHandler validates all data using the ValidationService
    before attempting any creation operations. All operations are
    performed in a specific order to maintain referential integrity.

    Attributes:
        article (ArticleService): Service for article operations.
        data (DataService): Service for data operations.
        model (ModelService): Service for model operations.
        param (ParamService): Service for parameter operations.
        situation (SituationService): Service for situation operations.
        validation (ValidationService): Service for data validation.
        compartment (CompartmentService): Service for compartment operations.

    """

    def __init__(self):
        """Initializes the ServiceHandler with all required sub-services."""
        self.article = ArticleService()
        self.data = DataService()
        self.model = ModelService()
        self.param = ParamService()
        self.situation = SituationService()
        self.validation = ValidationService()
        self.compartment = CompartmentService()

    def to_list(self, filters: FiltersDto | None = None) -> list:
        """Retrieve a list of models with optional filtering.

        Args:
            filters: Optional FiltersDto containing filter criteria.

        Returns:
            A list of ModelDto objects representing the filtered models.

        """
        return self.model.to_list(filters=filters)

    def get_by_id(self, name: str):
        """Retrieve a model by its unique identifier.

        Args:
            name: The unique identifier of the model to retrieve.

        Returns:
            Model: The Model instance matching the given name.

        Raises:
            NotFoundError: If no model is found with the given name.

        """
        return self.model.get_by_id(name)

    def get_all(self, name: str) -> ModelInfoDto:
        """Retrieve complete information about a model.

        Args:
            name: The unique identifier of the model.

        Returns:
            ModelInfoDto: A DTO containing all model data and its
                associated relationships.

        Raises:
            NotFoundError: If no model is found with the given name.

        """
        return self.model.get_all(name)

    def delete(self, name: str) -> bool:
        """Delete a model and all its relationships.

        Args:
            name: The unique identifier of the model to delete.

        Returns:
            bool: True if the model was successfully deleted.

        Raises:
            NotFoundError: If no model is found with the given name.

        """
        return self.model.delete(name)

    def create_complete(self, model_info: ModelInfoDto) -> bool:
        """Creates a complete model with all its associated entities.

        This method orchestrates the creation of a model and all its
        related entities in the correct order. It follows these steps:
            1. Validates all input data using ValidationService
            2. Creates or retrieves the article and links it to the model
            3. Creates or retrieves the situation and links it to the model
            4. Creates or retrieves the data (if provided) and links it
            5. Creates the model
            6. Creates or retrieves all compartments and links them
            7. Creates or retrieves all parameters and links them

        The method uses a "get or create" pattern for each related entity,
        catching :class:`~domain.errors.NotFoundError` when an entity
        does not yet exist and creating it in that case.

        Args:
            model_info: The ModelInfoDto containing all model data
                and its associated entities.

        Returns:
            bool: True if the model was successfully created, False
                if validation fails or the model already exists.

        """
        # Basic name validation
        validation_errors = self.validation.is_valid_model_info(model_info)
        if validation_errors:
            logger.error(
                f"Model {model_info.name} not created: Validation Error "
                f"({len(validation_errors)} problem(s))"
            )
            return False

        with db.atomic():
            # Article (get or create)
            try:
                self.article.get_by_id(model_info.article.name)
            except NotFoundError:
                self.article.create(
                    name=model_info.article.name,
                    author=model_info.article.author,
                    date=model_info.article.date,
                )

            # Situation (get or create)
            try:
                self.situation.get_by_id(model_info.situation.name)
            except NotFoundError:
                self.situation.create(
                    name=model_info.situation.name,
                    description=model_info.situation.description,
                )

            # Data (optional, get or create)
            if model_info.data:
                try:
                    self.data.get_by_id(model_info.data.name)
                except NotFoundError:
                    self.data.create(
                        name=model_info.data.name,
                        place=model_info.data.place,
                        date=model_info.data.date,
                        source=model_info.data.source,
                    )

            # Model
            try:
                self.model.create(
                    name=model_info.name,
                    situation=model_info.situation.name,
                    article=model_info.article.name,
                    data=model_info.data.name if model_info.data else None,
                )
            except DuplicateError:
                logger.error(f"Model {model_info.name} already exists")
                return False

            # Compartments
            for comp in model_info.compartments:
                try:
                    self.compartment.get_by_id(comp.name)
                except NotFoundError:
                    self.compartment.create(name=comp.name)

                self.compartment.set_relation_to_model(
                    modelName=model_info.name,
                    compartmentName=comp.name,
                    expression=comp.expression,
                )

            # Parameters
            for par in model_info.params:
                try:
                    self.param.get_by_id(par.name)
                except NotFoundError:
                    self.param.create(name=par.name)

                self.param.set_relation_to_model(
                    modelName=model_info.name,
                    paramName=par.name,
                    linear=par.linear,
                    meaning=par.meaning,
                    symbol=par.symbol,
                    min_value=par.min_value,
                    max_value=par.max_value,
                )

            logger.info(f"Model {model_info.name} created")
            return True
        return False
