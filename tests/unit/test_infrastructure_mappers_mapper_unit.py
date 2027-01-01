"""Unit tests for src.infrastructure.mappers.mapper — Mapper class.

Covers all domain-entity-to-DTO conversion methods. These are pure
functions, so tests verify output shape and field values.
"""

from datetime import date

import pytest

from application.dtos import (
    ArticleDto,
    CompartmentDto,
    DataDto,
    ModelInfoDto,
    ParamDto,
    ParamInfoDto,
    SituationDto,
)
from domain.models.article import Article
from domain.models.compartment import Compartment
from domain.models.data import Data
from domain.models.model_compartment import ModelCompartment
from domain.models.model_info import ModelInfo
from domain.models.model_param import ModelParam
from domain.models.param import Param
from domain.models.situation import Situation
from infrastructure.mappers.mapper import Mapper

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def mapper():
    """Provide a Mapper instance."""
    return Mapper()


@pytest.fixture
def sample_article():
    return Article(name="art_01", author="Author", date=date(2024, 1, 1))


@pytest.fixture
def sample_situation():
    return Situation(name="sit_01", description="A situation")


@pytest.fixture
def sample_data():
    return Data(name="dat_01", place="Lab", date=date(2024, 1, 1), source="url")


@pytest.fixture
def sample_compartment():
    return Compartment(name="comp_01")


@pytest.fixture
def sample_param():
    return Param(name="param_01")


@pytest.fixture
def sample_model_compartment():
    return ModelCompartment(model="m", compartment="c", expression="dC/dt")


@pytest.fixture
def sample_model_param():
    return ModelParam(model="m", param="p", linear=True, symbol="k", meaning="rate")


@pytest.fixture
def sample_model_info(
    sample_situation,
    sample_article,
    sample_compartment,
    sample_model_compartment,
    sample_param,
    sample_model_param,
    sample_data,
):
    return ModelInfo(
        name="model_01",
        compartments=[sample_model_compartment],
        params=[sample_model_param],
        situation=sample_situation,
        article=sample_article,
        data=sample_data,
    )


# ---------------------------------------------------------------------------
# Individual entity mappings
# ---------------------------------------------------------------------------


def test_to_article_dto(mapper, sample_article):
    """to_article_dto converts Article to ArticleDto with matching fields."""
    dto = mapper.to_article_dto(sample_article)
    assert isinstance(dto, ArticleDto)
    assert dto.name == "art_01"
    assert dto.author == "Author"
    assert dto.date == date(2024, 1, 1)


def test_to_situation_dto(mapper, sample_situation):
    """to_situation_dto converts Situation to SituationDto with matching fields."""
    dto = mapper.to_situation_dto(sample_situation)
    assert isinstance(dto, SituationDto)
    assert dto.name == "sit_01"
    assert dto.description == "A situation"


def test_to_data_dto(mapper, sample_data):
    """to_data_dto converts Data to DataDto with matching fields."""
    dto = mapper.to_data_dto(sample_data)
    assert isinstance(dto, DataDto)
    assert dto.name == "dat_01"
    assert dto.place == "Lab"
    assert dto.date == date(2024, 1, 1)
    assert dto.source == "url"


def test_to_data_dto_none_source(mapper):
    """to_data_dto handles Data with source=None."""
    data = Data(name="dat_01", place="Lab", date=date(2024, 1, 1))
    dto = mapper.to_data_dto(data)
    assert dto.source is None


def test_to_compartment_dto(mapper, sample_model_compartment):
    """to_compartment_dto converts ModelCompartment to CompartmentDto."""
    dto = mapper.to_compartment_dto(sample_model_compartment)
    assert isinstance(dto, CompartmentDto)
    assert dto.name == "c"
    assert dto.expression == "dC/dt"


def test_to_param_dto(mapper, sample_param):
    """to_param_dto converts Param to ParamDto with matching fields."""
    dto = mapper.to_param_dto(sample_param)
    assert isinstance(dto, ParamDto)
    assert dto.name == "param_01"


def test_to_param_info_dto(mapper, sample_model_param):
    """to_param_info_dto converts ModelParam to ParamInfoDto with matching fields."""
    dto = mapper.to_param_info_dto(sample_model_param)
    assert isinstance(dto, ParamInfoDto)
    assert dto.name == "p"
    assert dto.linear is True
    assert dto.symbol == "k"
    assert dto.meaning == "rate"
    assert dto.min_value is None
    assert dto.max_value is None


# ---------------------------------------------------------------------------
# Aggregate mapping
# ---------------------------------------------------------------------------


def test_to_model_info_dto(mapper, sample_model_info):
    """to_model_info_dto converts ModelInfo to ModelInfoDto with all nested DTOs."""
    dto = mapper.to_model_info_dto(sample_model_info)
    assert isinstance(dto, ModelInfoDto)
    assert dto.name == "model_01"
    assert len(dto.compartments) == 1
    assert dto.compartments[0].name == "c"
    assert dto.compartments[0].expression == "dC/dt"
    assert len(dto.params) == 1
    assert dto.params[0].name == "p"
    assert dto.params[0].symbol == "k"
    assert dto.situation.name == "sit_01"
    assert dto.article.name == "art_01"
    assert dto.data is not None
    assert dto.data.name == "dat_01"


def test_to_model_info_dto_no_data(
    mapper, sample_situation, sample_article, sample_model_compartment, sample_model_param
):
    """to_model_info_dto handles ModelInfo with data=None."""
    info = ModelInfo(
        name="model_01",
        compartments=[sample_model_compartment],
        params=[sample_model_param],
        situation=sample_situation,
        article=sample_article,
        data=None,
    )
    dto = mapper.to_model_info_dto(info)
    assert dto.data is None
