"""CLI input validation functions.

Validates CLI input data before passing to the service layer.
All functions raise ValidationError on failure.
"""

import re
from datetime import date
from typing import Any, Dict, List, Optional

from src.cli.errors import ValidationError

MIN_NAME_LENGTH = 8
NAME_PATTERN = re.compile(r"^[a-z][a-z0-9_]*$")  # snake_case starting with letter


def validate_model_name(name: str) -> str:
    """Validate a model name.

    Args:
        name: The model name to validate.

    Returns:
        The validated name.

    Raises:
        ValidationError: If the name is invalid.
    """
    if not name or not name.strip():
        raise ValidationError("Model name is required.", error_code="MISSING_NAME")

    name = name.strip()

    if len(name) < MIN_NAME_LENGTH:
        raise ValidationError(
            f"Model name '{name}' must contain at least {MIN_NAME_LENGTH} characters.",
            error_code="NAME_TOO_SHORT",
        )

    if not NAME_PATTERN.match(name):
        raise ValidationError(
            f"Model name '{name}' must be snake_case (lowercase letters, digits, underscores, starting with a letter).",
            error_code="INVALID_NAME_FORMAT",
        )

    return name


def validate_param_name(name: str) -> str:
    """Validate a parameter name.

    Args:
        name: The parameter name to validate.

    Returns:
        The validated name.

    Raises:
        ValidationError: If the name is invalid.
    """
    return validate_model_name(name)


def validate_compartment_name(name: str) -> str:
    """Validate a compartment name.

    Args:
        name: The compartment name to validate.

    Returns:
        The validated name.

    Raises:
        ValidationError: If the name is invalid.
    """
    return validate_model_name(name)


def validate_date(date_str: str) -> date:
    """Validate a date string in ISO format (YYYY-MM-DD).

    Args:
        date_str: The date string to validate.

    Returns:
        A date object.

    Raises:
        ValidationError: If the date is invalid.
    """
    try:
        return date.fromisoformat(date_str)
    except ValueError:
        raise ValidationError(
            f"Invalid date format: '{date_str}'. Expected YYYY-MM-DD.",
            error_code="INVALID_DATE",
        )


def validate_bounds(min_value: Optional[float], max_value: Optional[float]) -> None:
    """Validate that min_value <= max_value if both are provided.

    Args:
        min_value: Optional minimum bound.
        max_value: Optional maximum bound.

    Raises:
        ValidationError: If min_value > max_value.
    """
    if min_value is not None and max_value is not None:
        if min_value > max_value:
            raise ValidationError(
                f"min_value ({min_value}) cannot exceed max_value ({max_value}).",
                error_code="INVALID_BOUNDS",
            )


def validate_model_info_dict(data: Dict[str, Any]) -> None:
    """Validate a model info dictionary from JSON input.

    Args:
        data: The dictionary to validate.

    Raises:
        ValidationError: If any field is invalid.
    """
    if not isinstance(data, dict):
        raise ValidationError("Input must be a JSON object.", error_code="INVALID_INPUT")

    # Validate model name
    validate_model_name(data.get("name", ""))

    # Validate situation
    situation = data.get("situation", {})
    if not isinstance(situation, dict):
        raise ValidationError("situation must be an object.", error_code="INVALID_SITUATION")
    if not situation.get("name", "").strip():
        raise ValidationError("situation.name is required.", error_code="MISSING_SITUATION_NAME")

    # Validate article
    article = data.get("article", {})
    if not isinstance(article, dict):
        raise ValidationError("article must be an object.", error_code="INVALID_ARTICLE")
    if not article.get("name", "").strip():
        raise ValidationError("article.name is required.", error_code="MISSING_ARTICLE_NAME")
    if not article.get("author", "").strip():
        raise ValidationError("article.author is required.", error_code="MISSING_ARTICLE_AUTHOR")
    validate_date(article.get("date", "2024-01-01"))

    # Validate compartments
    compartments = data.get("compartments", [])
    if not isinstance(compartments, list) or len(compartments) == 0:
        raise ValidationError(
            "compartments must be a non-empty list.",
            error_code="MISSING_COMPARTMENTS",
        )
    for i, comp in enumerate(compartments):
        if not isinstance(comp, dict):
            raise ValidationError(
                f"compartments[{i}] must be an object.",
                error_code="INVALID_COMPARTMENT",
            )
        validate_compartment_name(comp.get("name", ""))
        if not comp.get("expression", "").strip():
            raise ValidationError(
                f"compartments[{i}].expression is required.",
                error_code="MISSING_COMPARTMENT_EXPRESSION",
            )

    # Validate parameters
    params = data.get("params", [])
    if not isinstance(params, list) or len(params) == 0:
        raise ValidationError(
            "params must be a non-empty list.",
            error_code="MISSING_PARAMS",
        )
    for i, param in enumerate(params):
        if not isinstance(param, dict):
            raise ValidationError(
                f"params[{i}] must be an object.",
                error_code="INVALID_PARAM",
            )
        validate_param_name(param.get("name", ""))
        if not param.get("symbol", "").strip():
            raise ValidationError(
                f"params[{i}].symbol is required.",
                error_code="MISSING_PARAM_SYMBOL",
            )
        if not param.get("meaning", "").strip():
            raise ValidationError(
                f"params[{i}].meaning is required.",
                error_code="MISSING_PARAM_MEANING",
            )
        validate_bounds(param.get("min_value"), param.get("max_value"))
