"""Data Transfer Object for parameter information within a model context."""

from dataclasses import dataclass

from .param_dto import ParamDto


@dataclass
class ParamInfoDto(ParamDto):
    """Data Transfer Object for parameter information within a model context.

    Unlike the base :class:`ParamDto` which contains only basic parameter
    data, this DTO includes the relationship metadata that describes how
    the parameter behaves within the model context.

    Attributes:
        name: Unique identifier of the parameter (inherited from
            :class:`ParamDto`).
        linear: Whether the model is linear with respect to this parameter.
        symbol: LaTeX symbol representing the parameter.
        meaning: Physical or mathematical description of the parameter.
        min_value: Minimum allowed value. None means no lower bound.
        max_value: Maximum allowed value. None means no upper bound.
    """

    linear: bool
    symbol: str
    meaning: str
    min_value: float | None = None
    max_value: float | None = None
