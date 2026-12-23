"""Domain entity: ModelParam.

Junction entity connecting a model to one of its parameters, with metadata.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ModelParam:
    """Represents the relationship between a model and a parameter.

    Attributes:
        model: Name of the model.
        param: Name of the parameter.
        linear: Whether the model is linear with respect to this parameter.
        meaning: Physical or mathematical description of the parameter.
        symbol: LaTeX symbol representing the parameter.
        min_value: Minimum allowed value. None means no lower bound.
        max_value: Maximum allowed value. None means no upper bound.
    """

    model: str
    param: str
    linear: bool
    meaning: str
    symbol: str
    min_value: float | None = None
    max_value: float | None = None
