"""ModelFilters value object for repository queries.

Encapsulates filter criteria for listing/finding domain entities.
Used by repository protocols in the domain layer so that application
and presentation layers can pass filter criteria without leaking
persistence concerns into domain.
"""


class ModelFilters:
    """Value object for filter criteria when querying models.

    Encapsulates all possible filter parameters that can be applied
    when searching for models in the encyclopedia. Each field
    represents a specific search criterion, and all fields are optional.

    Filters can be combined to narrow down search results. For example,
    searching for models with a specific name that also contain a
    particular parameter.

    Attributes:
        name_contains: Filter by model name (partial match).
        parameter_contains: Filter by parameter name (partial match).
        compartment_contains: Filter by compartment name (partial match).
        situation_contains: Filter by situation name (partial match).
        article_contains: Filter by article name (partial match).
        all_linear: If True, only return models where all parameters
            are linear. If False or None, no filter applied.
    """

    def __init__(
        self,
        name_contains: str | None,
        parameter_contains: str | None,
        compartment_contains: str | None,
        situation_contains: str | None,
        article_contains: str | None,
        all_linear: bool | None,
    ):
        self.name_contains = name_contains
        self.parameter_contains = parameter_contains
        self.compartment_contains = compartment_contains
        self.situation_contains = situation_contains
        self.article_contains = article_contains
        self.all_linear = all_linear
