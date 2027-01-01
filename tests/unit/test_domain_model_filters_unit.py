"""Unit tests for src.domain.model_filters — ModelFilters value object.

Covers construction with all filter fields, None values for optional
criteria, and field access.
"""

import pytest

from domain.model_filters import ModelFilters

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_model_filters():
    """Factory for ModelFilters with sensible defaults."""

    def _make_model_filters(
        name_contains=None,
        parameter_contains=None,
        compartment_contains=None,
        situation_contains=None,
        article_contains=None,
        all_linear=None,
    ):
        return ModelFilters(
            name_contains=name_contains,
            parameter_contains=parameter_contains,
            compartment_contains=compartment_contains,
            situation_contains=situation_contains,
            article_contains=article_contains,
            all_linear=all_linear,
        )

    return _make_model_filters


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name_contains", "parameter_contains", "all_linear"),
    [
        pytest.param("model", "param", True, id="name_and_param_and_linear"),
        pytest.param(None, None, False, id="none_and_not_linear"),
        pytest.param(None, None, None, id="all_none"),
        pytest.param("sit", None, None, id="only_name"),
    ],
)
def test_model_filters_construction(name_contains, parameter_contains, all_linear):
    """ModelFilters stores all fields as provided."""
    filters = ModelFilters(
        name_contains=name_contains,
        parameter_contains=parameter_contains,
        compartment_contains=None,
        situation_contains=None,
        article_contains=None,
        all_linear=all_linear,
    )
    assert filters.name_contains == name_contains
    assert filters.parameter_contains == parameter_contains
    assert filters.all_linear == all_linear


def test_model_filters_uses_factory_defaults(make_model_filters):
    """Factory produces ModelFilters with all None values."""
    filters = make_model_filters()
    assert filters.name_contains is None
    assert filters.parameter_contains is None
    assert filters.compartment_contains is None
    assert filters.situation_contains is None
    assert filters.article_contains is None
    assert filters.all_linear is None


# ---------------------------------------------------------------------------
# Field access (plain class, no __eq__)
# ---------------------------------------------------------------------------


def test_model_filters_fields_are_independent(make_model_filters):
    """Each ModelFilters instance holds its own field values."""
    f1 = make_model_filters(name_contains="alpha")
    f2 = make_model_filters(name_contains="beta")
    assert f1.name_contains == "alpha"
    assert f2.name_contains == "beta"
    assert f1 is not f2
