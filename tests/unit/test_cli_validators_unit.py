"""Unit tests for src.cli.validators.cli_validators.

Covers all validation functions that were previously at 0% coverage.
"""

from datetime import date

import pytest

from cli.errors import ValidationError
from cli.validators.cli_validators import (
    validate_bounds,
    validate_compartment_name,
    validate_date,
    validate_model_info_dict,
    validate_model_name,
    validate_param_name,
)

# ---------------------------------------------------------------------------
# validate_model_name
# ---------------------------------------------------------------------------


def test_validate_model_name_valid():
    """A valid snake_case name returns the name unchanged."""
    result = validate_model_name("valid_model_01")
    assert result == "valid_model_01"


def test_validate_model_name_with_underscores_and_digits():
    """Names with underscores and digits are valid."""
    result = validate_model_name("my_model_v2")
    assert result == "my_model_v2"


def test_validate_model_name_empty_raises():
    """An empty name raises ValidationError with MISSING_NAME."""
    with pytest.raises(ValidationError, match="Model name is required") as exc:
        validate_model_name("")
    assert exc.value.error_code == "MISSING_NAME"


def test_validate_model_name_whitespace_raises():
    """A whitespace-only name raises ValidationError with MISSING_NAME."""
    with pytest.raises(ValidationError, match="Model name is required") as exc:
        validate_model_name("   ")
    assert exc.value.error_code == "MISSING_NAME"


def test_validate_model_name_too_short_raises():
    """A name shorter than 8 characters raises ValidationError."""
    with pytest.raises(ValidationError, match="must contain at least 8 characters") as exc:
        validate_model_name("short")
    assert exc.value.error_code == "NAME_TOO_SHORT"


def test_validate_model_name_starts_with_digit_raises():
    """A name starting with a digit raises INVALID_NAME_FORMAT."""
    with pytest.raises(ValidationError, match="must be snake_case") as exc:
        validate_model_name("123invalid_name")
    assert exc.value.error_code == "INVALID_NAME_FORMAT"


def test_validate_model_name_with_hyphen_raises():
    """A name with a hyphen raises INVALID_NAME_FORMAT."""
    with pytest.raises(ValidationError, match="must be snake_case") as exc:
        validate_model_name("valid-name")
    assert exc.value.error_code == "INVALID_NAME_FORMAT"


def test_validate_model_name_with_uppercase_raises():
    """A name with uppercase letters raises INVALID_NAME_FORMAT."""
    with pytest.raises(ValidationError, match="must be snake_case") as exc:
        validate_model_name("ValidName")
    assert exc.value.error_code == "INVALID_NAME_FORMAT"


# ---------------------------------------------------------------------------
# validate_param_name
# ---------------------------------------------------------------------------


def test_validate_param_name_delegates_to_model_name():
    """validate_param_name delegates to validate_model_name."""
    result = validate_param_name("valid_param_01")
    assert result == "valid_param_01"


def test_validate_param_name_invalid_raises():
    """validate_param_name raises for invalid names."""
    with pytest.raises(ValidationError, match="must contain at least 8 characters"):
        validate_param_name("ab")


# ---------------------------------------------------------------------------
# validate_compartment_name
# ---------------------------------------------------------------------------


def test_validate_compartment_name_delegates_to_model_name():
    """validate_compartment_name delegates to validate_model_name."""
    result = validate_compartment_name("valid_comp_01")
    assert result == "valid_comp_01"


def test_validate_compartment_name_invalid_raises():
    """validate_compartment_name raises for invalid names."""
    with pytest.raises(ValidationError, match="must contain at least 8 characters"):
        validate_compartment_name("ab")


# ---------------------------------------------------------------------------
# validate_date
# ---------------------------------------------------------------------------


def test_validate_date_valid():
    """A valid ISO date string returns a date object."""
    result = validate_date("2024-01-01")
    assert result == date(2024, 1, 1)
    assert isinstance(result, date)


def test_validate_date_invalid_raises():
    """An invalid date string raises ValidationError with INVALID_DATE."""
    with pytest.raises(ValidationError, match="Invalid date format") as exc:
        validate_date("not-a-date")
    assert exc.value.error_code == "INVALID_DATE"


def test_validate_date_wrong_format_raises():
    """A non-ISO date format raises ValidationError."""
    with pytest.raises(ValidationError, match="Invalid date format"):
        validate_date("01/01/2024")


# ---------------------------------------------------------------------------
# validate_bounds
# ---------------------------------------------------------------------------


def test_validate_bounds_valid():
    """Valid bounds (min <= max) return None."""
    assert validate_bounds(0, 100) is None


def test_validate_bounds_equal():
    """Equal bounds return None."""
    assert validate_bounds(5, 5) is None


def test_validate_bounds_min_none():
    """min_value None with max_value set returns None."""
    assert validate_bounds(None, 100) is None


def test_validate_bounds_max_none():
    """max_value None with min_value set returns None."""
    assert validate_bounds(0, None) is None


def test_validate_bounds_both_none():
    """Both bounds None returns None."""
    assert validate_bounds(None, None) is None


def test_validate_bounds_min_greater_than_max_raises():
    """min_value > max_value raises ValidationError with INVALID_BOUNDS."""
    with pytest.raises(ValidationError, match="cannot exceed max_value") as exc:
        validate_bounds(100, 0)
    assert exc.value.error_code == "INVALID_BOUNDS"


# ---------------------------------------------------------------------------
# validate_model_info_dict
# ---------------------------------------------------------------------------


def _valid_model_dict():
    return {
        "name": "valid_model_01",
        "situation": {"name": "sit_test", "description": "A situation"},
        "article": {
            "name": "art_test",
            "author": "Test Author",
            "date": "2024-01-01",
        },
        "compartments": [{"name": "comp_test", "expression": "dC/dt = -k*C"}],
        "params": [
            {
                "name": "param_test",
                "linear": True,
                "symbol": "k",
                "meaning": "rate constant",
                "min_value": 0,
                "max_value": 100,
            }
        ],
    }


def test_validate_model_info_dict_valid():
    """A valid model dict passes validation."""
    validate_model_info_dict(_valid_model_dict())


def test_validate_model_info_dict_not_a_dict_raises():
    """A non-dict input raises ValidationError with INVALID_INPUT."""
    with pytest.raises(ValidationError, match="Input must be a JSON object") as exc:
        validate_model_info_dict("not a dict")
    assert exc.value.error_code == "INVALID_INPUT"


def test_validate_model_info_dict_missing_name_raises():
    """A missing name raises ValidationError via validate_model_name."""
    data = _valid_model_dict()
    data["name"] = ""
    with pytest.raises(ValidationError, match="Model name is required") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_NAME"


def test_validate_model_info_dict_name_too_short_raises():
    """A too-short name raises ValidationError."""
    data = _valid_model_dict()
    data["name"] = "short"
    with pytest.raises(ValidationError, match="must contain at least 8 characters") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "NAME_TOO_SHORT"


def test_validate_model_info_dict_situation_not_dict_raises():
    """A non-dict situation raises ValidationError."""
    data = _valid_model_dict()
    data["situation"] = "not a dict"
    with pytest.raises(ValidationError, match="situation must be an object") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "INVALID_SITUATION"


def test_validate_model_info_dict_situation_missing_name_raises():
    """A situation without a name raises ValidationError."""
    data = _valid_model_dict()
    data["situation"] = {}
    with pytest.raises(ValidationError, match=r"situation.name is required") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_SITUATION_NAME"


def test_validate_model_info_dict_article_not_dict_raises():
    """A non-dict article raises ValidationError."""
    data = _valid_model_dict()
    data["article"] = "not a dict"
    with pytest.raises(ValidationError, match="article must be an object") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "INVALID_ARTICLE"


def test_validate_model_info_dict_article_missing_name_raises():
    """An article without a name raises ValidationError."""
    data = _valid_model_dict()
    data["article"] = {"name": "", "author": "A", "date": "2024-01-01"}
    with pytest.raises(ValidationError, match=r"article.name is required") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_ARTICLE_NAME"


def test_validate_model_info_dict_article_missing_author_raises():
    """An article without an author raises ValidationError."""
    data = _valid_model_dict()
    data["article"] = {"name": "art", "author": "", "date": "2024-01-01"}
    with pytest.raises(ValidationError, match=r"article.author is required") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_ARTICLE_AUTHOR"


def test_validate_model_info_dict_article_invalid_date_raises():
    """An article with an invalid date raises ValidationError."""
    data = _valid_model_dict()
    data["article"] = {
        "name": "art",
        "author": "A",
        "date": "not-a-date",
    }
    with pytest.raises(ValidationError, match="Invalid date format") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "INVALID_DATE"


def test_validate_model_info_dict_compartments_not_list_raises():
    """Compartments that is not a list raises ValidationError."""
    data = _valid_model_dict()
    data["compartments"] = "not a list"
    with pytest.raises(ValidationError, match="compartments must be a non-empty list") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_COMPARTMENTS"


def test_validate_model_info_dict_compartments_empty_raises():
    """Empty compartments list raises ValidationError."""
    data = _valid_model_dict()
    data["compartments"] = []
    with pytest.raises(ValidationError, match="compartments must be a non-empty list") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_COMPARTMENTS"


def test_validate_model_info_dict_compartment_not_dict_raises():
    """A compartment that is not a dict raises ValidationError."""
    data = _valid_model_dict()
    data["compartments"] = ["not a dict"]
    with pytest.raises(ValidationError, match="must be an object") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "INVALID_COMPARTMENT"


def test_validate_model_info_dict_compartment_missing_name_raises():
    """A compartment without a name raises ValidationError."""
    data = _valid_model_dict()
    data["compartments"] = [{"name": "", "expression": "x"}]
    with pytest.raises(ValidationError, match="Model name is required") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_NAME"


def test_validate_model_info_dict_compartment_missing_expression_raises():
    """A compartment without an expression raises ValidationError."""
    data = _valid_model_dict()
    data["compartments"] = [{"name": "compartment_01", "expression": ""}]
    with pytest.raises(ValidationError, match="expression is required") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_COMPARTMENT_EXPRESSION"


def test_validate_model_info_dict_params_not_list_raises():
    """Params that is not a list raises ValidationError."""
    data = _valid_model_dict()
    data["params"] = "not a list"
    with pytest.raises(ValidationError, match="params must be a non-empty list") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_PARAMS"


def test_validate_model_info_dict_params_empty_raises():
    """Empty params list raises ValidationError."""
    data = _valid_model_dict()
    data["params"] = []
    with pytest.raises(ValidationError, match="params must be a non-empty list") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_PARAMS"


def test_validate_model_info_dict_param_not_dict_raises():
    """A param that is not a dict raises ValidationError."""
    data = _valid_model_dict()
    data["params"] = ["not a dict"]
    with pytest.raises(ValidationError, match="must be an object") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "INVALID_PARAM"


def test_validate_model_info_dict_param_missing_name_raises():
    """A param without a name raises ValidationError."""
    data = _valid_model_dict()
    data["params"] = [{"name": "", "symbol": "s", "meaning": "m"}]
    with pytest.raises(ValidationError, match="Model name is required") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_NAME"


def test_validate_model_info_dict_param_missing_symbol_raises():
    """A param without a symbol raises ValidationError."""
    data = _valid_model_dict()
    data["params"] = [{"name": "param_01", "symbol": "", "meaning": "m"}]
    with pytest.raises(ValidationError, match="symbol is required") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_PARAM_SYMBOL"


def test_validate_model_info_dict_param_missing_meaning_raises():
    """A param without a meaning raises ValidationError."""
    data = _valid_model_dict()
    data["params"] = [{"name": "param_01", "symbol": "s", "meaning": ""}]
    with pytest.raises(ValidationError, match="meaning is required") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "MISSING_PARAM_MEANING"


def test_validate_model_info_dict_invalid_bounds_raises():
    """A param with min_value > max_value raises ValidationError."""
    data = _valid_model_dict()
    data["params"] = [
        {
            "name": "param_01",
            "symbol": "s",
            "meaning": "m",
            "min_value": 100,
            "max_value": 0,
        }
    ]
    with pytest.raises(ValidationError, match="cannot exceed max_value") as exc:
        validate_model_info_dict(data)
    assert exc.value.error_code == "INVALID_BOUNDS"
