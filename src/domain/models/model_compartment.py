"""Domain entity: ModelCompartment.

Junction entity connecting a model to one of its compartments.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ModelCompartment:
    """Represents the relationship between a model and a compartment.

    Attributes:
        model: Name of the model.
        compartment: Name of the compartment.
        expression: Mathematical expression of the compartment in that model.
    """

    model: str
    compartment: str
    expression: str
