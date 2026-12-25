"""Data Transfer Object for complete model information."""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from .model_dto import ModelDto

if TYPE_CHECKING:
    from .compartment_dto import CompartmentDto
    from .param_info_dto import ParamInfoDto


@dataclass
class ModelInfoDto(ModelDto):
    """Data Transfer Object for complete model information.

    Unlike the base :class:`ModelDto` which contains only basic
    information, this DTO provides the full context of a model with
    all its relationships and metadata.

    Attributes:
        name: Unique identifier of the model (inherited from
            :class:`BaseDto` via :class:`ModelDto`).
        compartments: List of compartments associated with the model.
        params: List of parameters associated with the model,
            including metadata.
        situation: The situation associated with the model.
        article: The article associated with the model.
        data: Optional data entry associated with the model.
    """

    compartments: list[CompartmentDto] = field(default_factory=list)
    params: list[ParamInfoDto] = field(default_factory=list)
