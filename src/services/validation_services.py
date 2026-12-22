"""Service class for validating model data and related entities.

This service provides validation methods for all entities in the system:
models, compartments, parameters, articles, situations, and data.
It ensures that data meets business rules before being passed to the
application layer for persistence.

Unlike the previous implementation, validation methods return a
``list[ValidationError]`` (empty when valid) instead of a boolean, so
all validation problems are collected and reported at once rather than
short-circuiting on the first failure.

The service validates:
    - Name length (between 8 and 100 characters)
    - Name is not None or empty
    - Dates are not in the future
    - All fields are properly formatted
    - Parameter bounds (min_value <= max_value)

Validation is performed at the DTO level before passing data to
the service layer for persistence.

Attributes:
    MIN_NAME_SIZE (int): Minimum allowed length for a name (8 characters).
    MAX_NAME_SIZE (int): Maximum allowed length for a name (100 characters).
    MAX_DATE (datetime): Maximum allowed date (today's date).

"""

import logging
from datetime import date

from domain.errors import ValidationError as DomainValidationError
from dtos import CompartmentDto, ModelInfoDto, ParamDto, ParamInfoDto

logger = logging.getLogger(__name__)


class ValidationService:
    """Service class for validating model data and related entities."""

    # Name validation constants
    MIN_NAME_SIZE = 8
    MAX_NAME_SIZE = 100

    # Date validation constants
    MAX_DATE = date.today()

    # ------------------------------------------------------------------
    # ModelInfo aggregate validation
    # ------------------------------------------------------------------

    def is_valid_model_info(self, model_info: ModelInfoDto) -> list[DomainValidationError]:
        """Validates all data within a ModelInfoDto.

        Collects every validation problem across the model and its
        nested objects (compartments, parameters, situation, article,
        data) and returns them as a list. An empty list means valid.

        Args:
            model_info: The ModelInfoDto to validate.

        Returns:
            list[ValidationError]: All validation problems found, or an
                empty list when the model info is valid.

        """
        errors: list[DomainValidationError] = []
        errors.extend(self.validate_model_info_names(model_info))
        if errors:
            logger.warning("Failed Validation: %d error(s) found", len(errors))
        else:
            logger.info("Successful Validation")
        return errors

    def validate_model_info_names(self, model_info: ModelInfoDto) -> list[DomainValidationError]:
        """Validates all name and date fields within a ModelInfoDto.

        Args:
            model_info: The ModelInfoDto to validate.

        Returns:
            list[ValidationError]: All validation problems found.

        """
        errors: list[DomainValidationError] = []
        errors.extend(self.is_valid_name(model_info.name, field="Model Name"))
        errors.extend(self.is_valid_name(model_info.situation.name, field="Situation Name"))
        errors.extend(self.is_valid_name(model_info.article.name, field="Article Name"))
        errors.extend(self.is_valid_name(model_info.article.author, field="Article Author"))
        errors.extend(self.is_valid_date(model_info.article.date, field="Article Date"))

        if model_info.data is not None:
            errors.extend(self.is_valid_name(model_info.data.name, field="Data Name"))
            errors.extend(self.is_valid_date(model_info.data.date, field="Data Date"))
        else:
            errors.extend(self.validate_compartments_names(model_info.compartments))
            errors.extend(self.validate_parameters_names(model_info.params))
            errors.extend(self.validate_parameters_bounds(model_info.params))

        return errors

    # ------------------------------------------------------------------
    # Compartments
    # ------------------------------------------------------------------

    def validate_compartments_names(
        self, compartments: list[CompartmentDto]
    ) -> list[DomainValidationError]:
        """Validates all compartment names in a list.

        Args:
            compartments: List of CompartmentDto objects to validate.

        Returns:
            list[ValidationError]: All validation problems found.

        """
        errors: list[DomainValidationError] = []
        for comp in compartments:
            errors.extend(self.is_valid_name(comp.name, field="Compartment Name"))
        return errors

    # ------------------------------------------------------------------
    # Parameters
    # ------------------------------------------------------------------

    def validate_parameters_names(
        self, parameters: list[ParamDto]
    ) -> list[DomainValidationError]:
        """Validates all parameter names in a list.

        Args:
            parameters: List of ParamDto objects to validate.

        Returns:
            list[ValidationError]: All validation problems found.

        """
        errors: list[DomainValidationError] = []
        for param in parameters:
            errors.extend(self.is_valid_name(param.name, field="Param Name"))
        return errors

    def validate_parameters_bounds(
        self, parameters: list[ParamDto]
    ) -> list[DomainValidationError]:
        """Validates parameter bounds (min_value <= max_value).

        Only ``ParamInfoDto`` objects carry ``min_value``/``max_value``.

        Args:
            parameters: List of ParamDto objects to validate.

        Returns:
            list[ValidationError]: All validation problems found.

        """
        errors: list[DomainValidationError] = []
        for param in parameters:
            if isinstance(param, ParamInfoDto):
                min_val = param.min_value
                max_val = param.max_value
                if (
                    min_val is not None
                    and max_val is not None
                    and min_val > max_val
                ):
                    errors.append(
                        DomainValidationError(
                            f"Invalid bounds for parameter '{param.name}': "
                            f"min_value ({min_val}) cannot exceed max_value ({max_val})",
                            error_code="INVALID_BOUNDS",
                        )
                    )
        return errors

    # ------------------------------------------------------------------
    # Primitive validators
    # ------------------------------------------------------------------

    def is_valid_name(
        self, name: str, field: str = "Name"
    ) -> list[DomainValidationError]:
        """Validates a name against length requirements.

        A valid name must:
            - Not be None or empty
            - Be at least MIN_NAME_SIZE characters long
            - Be at most MAX_NAME_SIZE characters long

        Args:
            name: The name string to validate.
            field: Human-readable field name for error messages.

        Returns:
            list[ValidationError]: All validation problems found.

        """
        errors: list[DomainValidationError] = []
        if name is None:
            errors.append(
                DomainValidationError("Name can't be empty", error_code="MISSING_NAME")
            )
            return errors
        if len(name) >= self.MAX_NAME_SIZE:
            errors.append(
                DomainValidationError(
                    f"Invalid {field} {name}: It must contain at most "
                    f"{self.MAX_NAME_SIZE} characters",
                    error_code="NAME_TOO_LONG",
                )
            )
        if len(name) < self.MIN_NAME_SIZE:
            errors.append(
                DomainValidationError(
                    f"Invalid {field} {name}: it must contain at least "
                    f"{self.MIN_NAME_SIZE} characters",
                    error_code="NAME_TOO_SHORT",
                )
            )
        return errors

    def is_valid_date(
        self, value: date, field: str = "Date"
    ) -> list[DomainValidationError]:
        """Validates a date against business rules.

        A valid date must:
            - Not be None
            - Not be in the future (must be <= today's date)

        Args:
            value: The date object to validate.
            field: Human-readable field name for error messages.

        Returns:
            list[ValidationError]: All validation problems found.

        """
        errors: list[DomainValidationError] = []
        if value is None:
            errors.append(
                DomainValidationError("Date can't be empty", error_code="MISSING_DATE")
            )
            return errors
        if value > self.MAX_DATE:
            errors.append(
                DomainValidationError(
                    f"Invalid {field} {value}: date can't be in the future",
                    error_code="INVALID_DATE",
                )
            )
        return errors
