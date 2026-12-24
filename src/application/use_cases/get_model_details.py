"""Use case: retrieve full details for a single model."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from domain.models.model_info import ModelInfo as DomainModelInfo
    from domain.unit_of_work import AbstractUnitOfWork


class GetModelDetailsUseCase:
    """Returns the full aggregate (model + all related entities) by name."""

    def __init__(self, uow: AbstractUnitOfWork) -> None:
        self.uow = uow

    def execute(self, name: str) -> DomainModelInfo:
        """Return the full model aggregate for ``name``.

        Args:
            name: Unique identifier of the model.

        Returns:
            The :class:`~domain.models.model_info.ModelInfo` aggregate.

        Raises:
            NotFoundError: if no model matches ``name``.
        """
        with self.uow as uow:
            return uow.models.get_full(name)
