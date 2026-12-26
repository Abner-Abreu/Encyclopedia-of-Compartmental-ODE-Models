"""Use case: export all models with full details."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from domain.models.model_info import ModelInfo as DomainModelInfo
    from domain.unit_of_work import AbstractUnitOfWork


class ExportModelsUseCase:
    """Returns the full aggregate for every model in the system."""

    def __init__(self, uow: AbstractUnitOfWork) -> None:
        self.uow = uow

    def execute(self) -> list[DomainModelInfo]:
        """Return full details for all models, ordered by name ascending.

        Returns:
            A list of :class:`~domain.models.model_info.ModelInfo` aggregates.
        """
        with self.uow as uow:
            models = uow.models.find_filtered(None)
            return [uow.models.get_full(m.name) for m in models]
