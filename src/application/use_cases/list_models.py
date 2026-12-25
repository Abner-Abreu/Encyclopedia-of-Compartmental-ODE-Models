"""Use case: list models with optional filtering."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from domain.model_filters import ModelFilters
    from domain.models.model import Model as DomainModel
    from domain.unit_of_work import AbstractUnitOfWork


class ListModelsUseCase:
    """Returns models matching the given filters."""

    def __init__(self, uow: AbstractUnitOfWork) -> None:
        self.uow = uow

    def execute(self, filters: ModelFilters | None = None) -> list[DomainModel]:
        """Return models matching ``filters``, ordered by name ascending.

        Args:
            filters: Optional :class:`~domain.model_filters.ModelFilters`
                with filter criteria.

        Returns:
            A list of :class:`~domain.models.model.Model` domain entities.
        """
        with self.uow as uow:
            return uow.models.find_filtered(filters)
