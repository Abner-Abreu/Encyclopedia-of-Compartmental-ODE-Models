"""Integration tests for the cli_validators module.

Exercises all validation functions (model name, param name, compartment name,
date, bounds, and model info dict) covering both valid and invalid branches.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from cli.errors import ValidationError
from cli.validators.cli_validators import (
    validate_bounds,
    validate_compartment_name,
    validate_date,
    validate_model_info_dict,
    validate_model_name,
    validate_param_name,
)

_VALID_MODEL_DICT = {
    "name": "model_alpha_01",
    "situation": {"name": "sit_alpha", "description": "Alpha situation"},
    "article": {
        "name": "art_alpha",
        "author": "Test Author",
        "date": "2024-01-01",
    },
    "compartments": [{"name": "compartment_a1", "expression": "dA/dt = -k*A"}],
    "params": [
        {
            "name": "param_a1",
            "linear": True,
            "symbol": "k",
            "meaning": "rate constant",
            "min_value": 0,
            "max_value": 100,
        }
    ],
}


# ---------------------------------------------------------------------------
# validate_model_name
# ---------------------------------------------------------------------------


def test_validate_model_name_valid():
    """A valid snake_case name is returned unchanged."""
    assert validate_model_name("model_alpha_01") == "model_alpha_01"


def test_validate_model_name_strips_whitespace():
    """Leading/trailing whitespace is stripped before validation."""
    assert validate_model_name("  model_alpha_01  ") == "model_alpha_01"


def test_validate_model_name_empty():
    """An empty name raises MISSING_NAME."""
    with pytest.raises(ValidationError, match="Model name is required") as exc:
        validate_model_name("")
    assert exc.value.error_code == "MISSING_NAME"


def test_validate_model_name_whitespace_only():
    """A whitespace-only name raises MISSING_NAME."""
    with pytest.raises(ValidationError, match="Model name is required") as exc:
        validate_model_name("   ")
    assert exc.value.error_code == "MISSING_NAME"


def test_validate_model_name_too_short():
    """A name shorter than 8 chars raises NAME_TOO_SHORT."""
    with pytest.raises(ValidationError, match="must contain at least 8 characters") as exc:
        validate_model_name("abc")
    assert exc.value.error_code == "NAME_TOO_SHORT"


def test_validate_model_name_invalid_format():
    """A non-snake_case name raises INVALID_NAME_FORMAT."""
    with pytest.raises(ValidationError, match="must be snake_case") as exc:
        validate_model_name("Model-Name")
    assert exc.value.error_code == "INVALID_NAME_FORMAT"


def test_validate_model_name_starts_with_digit():
    """A name starting with a digit raises INVALID_NAME_FORMAT."""
    with pytest.raises(ValidationError, match="must be snake_case") as exc:
        validate_model_name("1modelname")
    assert exc.value.error_code == "INVALID_NAME_FORMAT"


# ---------------------------------------------------------------------------
# validate_param_name / validate_compartment_name
# ---------------------------------------------------------------------------


def test_validate_param_name_delegates_to_model_name():
    """validate_param_name reuses validate_model_name."""
    assert validate_param_name("param_alpha_01") == "param_alpha_01"


def test_validate_compartment_name_delegates_to_model_name():
    """validate_compartment_name reuses validate_model_name."""
    assert validate_compartment_name("comp_alpha_01") == "comp_alpha_01"


# ---------------------------------------------------------------------------
# validate_date
# ---------------------------------------------------------------------------


def test_validate_date_valid():
    """A valid ISO date string is parsed to a date object."""
    from datetime import date

    assert validate_date("2024-01-01") == date(2024, 1, 1)


def test_validate_date_invalid():
    """An invalid date string raises INVALID_DATE."""
    with pytest.raises(ValidationError, match="Invalid date format") as exc:
        validate_date("not-a-date")
    assert exc.value.error_code == "INVALID_DATE"


# ---------------------------------------------------------------------------
# validate_bounds
# ---------------------------------------------------------------------------


def test_validate_bounds_valid():
    """Valid bounds (min <= max) raise nothing."""
    validate_bounds(0, 100)
    validate_bounds(None, None)
    validate_bounds(None, 100)
    validate_bounds(0, None)


def test_validate_bounds_invalid():
    """min_value greater than max_value raises INVALID_BOUNDS."""
    with pytest.raises(ValidationError, match="cannot exceed max_value") as exc:
        validate_bounds(100, 0)
    assert exc.value.error_code == "INVALID_BOUNDS"


# ---------------------------------------------------------------------------
# validate_model_info_dict
# ---------------------------------------------------------------------------


def test_validate_model_info_dict_valid():
    """A fully valid model info dict passes validation."""
    validate_model_info_dict(_VALID_MODEL_DICT)


def test_validate_model_info_dict_not_dict():
    """A non-dict input raises INVALID_INPUT."""
    with pytest.raises(ValidationError, match="Input must be a JSON object") as exc:
        validate_model_info_dict("not a dict")
    assert exc.value.error_code == "INVALID_INPUT"


def test_validate_model_info_dict_missing_name():
    """A missing model name raises MISSING_NAME."""
    data = dict(_VALID_MODEL_DICT)
    data["name"] = ""
    with pytest.raises(ValidationError, match="Model name is required") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_NAME"


def test_validate_model_info_dict_situation_not_dict():
    """A non-dict situation raises INVALID_SITUATION."""
    data = dict(_VALID_MODEL_DICT)
    data["situation"] = "not-a-dict"
    with pytest.raises(ValidationError, match="situation must be an object") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "INVALID_SITUATION"


def test_validate_model_info_dict_missing_situation_name():
    """A situation without a name raises MISSING_SITUATION_NAME."""
    data = dict(_VALID_MODEL_DICT)
    data["situation"] = {}
    with pytest.raises(ValidationError, match=r"situation.name is required") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_SITUATION_NAME"


def test_validate_model_info_dict_article_not_dict():
    """A non-dict article raises INVALID_ARTICLE."""
    data = dict(_VALID_MODEL_DICT)
    data["article"] = "not-a-dict"
    with pytest.raises(ValidationError, match="article must be an object") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "INVALID_ARTICLE"


def test_validate_model_info_dict_missing_article_name():
    """An article without a name raises MISSING_ARTICLE_NAME."""
    data = dict(_VALID_MODEL_DICT)
    data["article"] = {"author": "Author", "date": "2024-01-01"}
    with pytest.raises(ValidationError, match=r"article.name is required") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_ARTICLE_NAME"


def test_validate_model_info_dict_missing_article_author():
    """An article without an author raises MISSING_ARTICLE_AUTHOR."""
    data = dict(_VALID_MODEL_DICT)
    data["article"] = {"name": "art", "date": "2024-01-01"}
    with pytest.raises(ValidationError, match=r"article.author is required") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_ARTICLE_AUTHOR"


def test_validate_model_info_dict_invalid_article_date():
    """An invalid article date raises INVALID_DATE."""
    data = dict(_VALID_MODEL_DICT)
    data["article"] = {"name": "art", "author": "Author", "date": "bad-date"}
    with pytest.raises(ValidationError, match="Invalid date format") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "INVALID_DATE"


def test_validate_model_info_dict_compartments_empty():
    """Empty compartments raises MISSING_COMPARTMENTS."""
    data = dict(_VALID_MODEL_DICT)
    data["compartments"] = []
    with pytest.raises(ValidationError, match="compartments must be a non-empty list") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_COMPARTMENTS"


def test_validate_model_info_dict_compartment_not_dict():
    """A non-dict compartment raises INVALID_COMPARTMENT."""
    data = dict(_VALID_MODEL_DICT)
    data["compartments"] = ["not-a-dict"]
    with pytest.raises(ValidationError, match="must be an object") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "INVALID_COMPARTMENT"


def test_validate_model_info_dict_compartment_invalid_name():
    """A compartment with an invalid name raises INVALID_NAME_FORMAT."""
    data = dict(_VALID_MODEL_DICT)
    data["compartments"] = [{"name": "Bad Name", "expression": "dx"}]
    with pytest.raises(ValidationError, match="must be snake_case") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "INVALID_NAME_FORMAT"


def test_validate_model_info_dict_compartment_missing_expression():
    """A compartment without an expression raises MISSING_COMPARTMENT_EXPRESSION."""
    data = dict(_VALID_MODEL_DICT)
    data["compartments"] = [{"name": "compartment_a1"}]
    with pytest.raises(ValidationError, match="expression is required") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_COMPARTMENT_EXPRESSION"


def test_validate_model_info_dict_params_empty():
    """Empty params raises MISSING_PARAMS."""
    data = dict(_VALID_MODEL_DICT)
    data["params"] = []
    with pytest.raises(ValidationError, match="params must be a non-empty list") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_PARAMS"


def test_validate_model_info_dict_param_not_dict():
    """A non-dict param raises INVALID_PARAM."""
    data = dict(_VALID_MODEL_DICT)
    data["params"] = ["not-a-dict"]
    with pytest.raises(ValidationError, match="must be an object") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "INVALID_PARAM"


def test_validate_model_info_dict_param_invalid_name():
    """A param with an invalid name raises INVALID_NAME_FORMAT."""
    data = dict(_VALID_MODEL_DICT)
    data["params"] = [{"name": "Bad Name", "symbol": "k", "meaning": "m"}]
    with pytest.raises(ValidationError, match="must be snake_case") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "INVALID_NAME_FORMAT"


def test_validate_model_info_dict_param_missing_symbol():
    """A param without a symbol raises MISSING_PARAM_SYMBOL."""
    data = dict(_VALID_MODEL_DICT)
    data["params"] = [{"name": "param_a1", "meaning": "m"}]
    with pytest.raises(ValidationError, match="symbol is required") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_PARAM_SYMBOL"


def test_validate_model_info_dict_param_missing_meaning():
    """A param without a meaning raises MISSING_PARAM_MEANING."""
    data = dict(_VALID_MODEL_DICT)
    data["params"] = [{"name": "param_a1", "symbol": "k"}]
    with pytest.raises(ValidationError, match="meaning is required") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_PARAM_MEANING"


def test_validate_model_info_dict_param_invalid_bounds():
    """A param with min_value > max_value raises INVALID_BOUNDS."""
    data = dict(_VALID_MODEL_DICT)
    data["params"] = [
        {
            "name": "param_a1",
            "symbol": "k",
            "meaning": "m",
            "min_value": 100,
            "max_value": 0,
        }
    ]
    with pytest.raises(ValidationError, match="cannot exceed max_value") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "INVALID_BOUNDS"
