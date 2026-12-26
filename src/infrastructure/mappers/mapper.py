"""Application-layer DTO mappers.

Converts domain entities to DTOs for the presentation layer.  These
functions live in the infrastructure layer because they depend on both
domain entities and application DTOs.
"""

from typing import TYPE_CHECKING

from application.dtos import (
    ArticleDto,
    CompartmentDto,
    DataDto,
    ModelInfoDto,
    ParamDto,
    ParamInfoDto,
    SituationDto,
)

if TYPE_CHECKING:
    from domain.models.article import Article as DomainArticle
    from domain.models.data import Data as DomainData
    from domain.models.model_compartment import (
        ModelCompartment as DomainModelCompartment,
    )
    from domain.models.model_info import ModelInfo as DomainModelInfo
    from domain.models.model_param import ModelParam as DomainModelParam
    from domain.models.param import Param as DomainParam
    from domain.models.situation import Situation as DomainSituation


class Mapper:
    """Maps domain entities to application DTOs.

    All methods are pure functions of their input entity.
    """

    def to_article_dto(self, article: DomainArticle) -> ArticleDto:
        """Convert a domain :class:`~domain.models.article.Article` to an
        :class:`~application.dtos.article_dto.ArticleDto`.
        """
        return ArticleDto(name=article.name, author=article.author, date=article.date)

    def to_situation_dto(self, situation: DomainSituation) -> SituationDto:
        """Convert a domain :class:`~domain.models.situation.Situation` to an
        :class:`~application.dtos.situation_dto.SituationDto`.
        """
        return SituationDto(name=situation.name, description=situation.description)

    def to_data_dto(self, data: DomainData) -> DataDto:
        """Convert a domain :class:`~domain.models.data.Data` to an
        :class:`~application.dtos.data_dto.DataDto`.
        """
        return DataDto(
            name=data.name,
            date=data.date,
            place=data.place,
            source=data.source,
        )

    def to_compartment_dto(self, model_compartment: DomainModelCompartment) -> CompartmentDto:
        """Convert a domain
        :class:`~domain.models.model_compartment.ModelCompartment` to an
        :class:`~application.dtos.compartment_dto.CompartmentDto`.
        """
        return CompartmentDto(
            name=model_compartment.compartment,
            expression=model_compartment.expression,
        )

    def to_param_dto(self, param: DomainParam) -> ParamDto:
        """Convert a domain :class:`~domain.models.param.Param` to an
        :class:`~application.dtos.param_dto.ParamDto`.
        """
        return ParamDto(name=param.name)

    def to_param_info_dto(self, model_param: DomainModelParam) -> ParamInfoDto:
        """Convert a domain :class:`~domain.models.model_param.ModelParam` to an
        :class:`~application.dtos.param_info_dto.ParamInfoDto`.
        """
        return ParamInfoDto(
            name=model_param.param,
            linear=model_param.linear,
            symbol=model_param.symbol,
            meaning=model_param.meaning,
            min_value=model_param.min_value,
            max_value=model_param.max_value,
        )

    def to_model_info_dto(self, model_info: DomainModelInfo) -> ModelInfoDto:
        """Convert a domain :class:`~domain.models.model_info.ModelInfo`
        aggregate to an :class:`~application.dtos.model_info_dto.ModelInfoDto`.
        """
        return ModelInfoDto(
            name=model_info.name,
            compartments=[self.to_compartment_dto(c) for c in model_info.compartments],
            params=[self.to_param_info_dto(p) for p in model_info.params],
            situation=self.to_situation_dto(model_info.situation),
            article=self.to_article_dto(model_info.article),
            data=self.to_data_dto(model_info.data) if model_info.data else None,
        )
