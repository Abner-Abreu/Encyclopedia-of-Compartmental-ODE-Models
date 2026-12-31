"""Unit tests for src.domain.models.model — Model domain entity.

Covers construction, optional data default, immutability, and equality.
"""

from dataclasses import FrozenInstanceError

import pytest

from domain.models.model import Model

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def make_model():
    """Factory for Model entities with sensible defaults."""

    def _make_model(
        name="model_alpha_01",
        situation="sit_01",
        article="art_01",
        data=None,
    ):
        return Model(name=name, situation=situation, article=article, data=data)

    return _make_model


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "situation", "article", "data"),
    [
        pytest.param(
            "model_01",
            "sit_01",
            "art_01",
            "dat_01",
            id="with_data",
        ),
        pytest.param(
            "model_02",
            "sit_02",
            "art_02",
            None,
            id="without_data",
        ),
    ],
)
def test_model_construction(name, situation, article, data):
    """Model stores name, situation, article, and optional data as provided."""
    model = Model(name=name, situation=situation, article=article, data=data)
    assert model.name == name
    assert model.situation == situation
    assert model.article == article
    assert model.data == data


def test_model_uses_factory_defaults(make_model):
    """Factory produces a valid Model with default values."""
    model = make_model()
    assert model.name == "model_alpha_01"
    assert model.situation == "sit_01"
    assert model.article == "art_01"
    assert model.data is None


def test_model_data_defaults_to_none():
    """Model.data defaults to None when not provided."""
    model = Model(name="model_01", situation="sit_01", article="art_01")
    assert model.data is None


# ---------------------------------------------------------------------------
# Immutability (frozen dataclass)
# ---------------------------------------------------------------------------


def test_model_is_frozen(make_model):
    """Model fields cannot be reassigned after construction."""
    model = make_model()
    with pytest.raises(FrozenInstanceError, match="cannot assign to field"):
        model.name = "new_name"


# ---------------------------------------------------------------------------
# Equality
# ---------------------------------------------------------------------------


def test_model_equality(make_model):
    """Models with identical fields are equal."""
    assert make_model() == make_model()


def test_model_inequality(make_model):
    """Models with different names are not equal."""
    assert make_model(name="model_01") != make_model(name="model_02")
