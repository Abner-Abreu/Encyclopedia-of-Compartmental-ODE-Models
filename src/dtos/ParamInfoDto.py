from .ParamDto import ParamDto

from database import Param, ModelParam

class ParamInfoDto(ParamDto):
    """
    Data Transfer Object for parameter information within a model context.

    This DTO encapsulates the detailed information about a parameter as it
    relates to a specific model. Unlike the base ParamDto which contains
    only basic parameter data, this DTO includes the relationship metadata
    that describes how the parameter behaves within the model context.

    It is used primarily when displaying model details, showing not just
    which parameters a model has, but also their linearity, symbol,
    physical meaning, and allowed value range specific to that model.

    Attributes:
        name (str): Unique identifier of the parameter (inherited from BaseDto).
        linear (bool): Indicates whether the model is linear with respect
            to this parameter.
        symbol (str): Symbol representing the parameter in the
            context of this model (e.g., '\\alpha', '\\omega_0').
        meaning (str): Physical or mathematical description of the
            parameter's meaning in the context of this model.
        min_value (float, optional): Minimum allowed value. None = no lower bound.
        max_value (float, optional): Maximum allowed value. None = no upper bound.
    """
    def __init__(self, 
                 name: str,
                 linear: bool,
                 symbol: str,
                 meaning: str,
                 min_value: float | None = None,
                 max_value: float | None = None):
        super().__init__(name)
        self.linear = linear
        self.symbol = symbol
        self.meaning = meaning
        self.min_value = min_value
        self.max_value = max_value

    @classmethod
    def from_entity(cls, relationship: ModelParam) -> ParamInfoDto:
        """
        Creates an instance of ParamInfoDto from an ModelParam entity.
        
        Args:
            relationship (ModelParam): ModelParam entity from which 
                information would be obtained.
        
        Returns:
            ParamInfoDto: Dto with full information about the param and 
                its relation with a model.
        """
        return ParamInfoDto(
            name=relationship.param.name,
            linear=relationship.linear,
            symbol=relationship.symbol,
            meaning=relationship.meaning,
            min_value=relationship.min_value,
            max_value=relationship.max_value
        )