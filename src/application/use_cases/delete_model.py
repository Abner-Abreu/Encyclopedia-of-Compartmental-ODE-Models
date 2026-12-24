"""Use case: delete a model and all of its relationships."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from domain.unit_of_work import AbstractUnitOfWork


class DeleteModelUseCase:
    """Removes a model and every relationship row that references it."""

    def __init__(self, uow: AbstractUnitOfWork) -> None:
        self.uow = uow

    def execute(self, name: str) -> bool:
        """Delete the model with ``name`` and all its relationships.

        Args:
            name: Unique identifier of the model to delete.

        Returns:
            ``True`` when the model existed and was deleted, ``False`` when
            no model with that name exists.
        """
        with self.uow as uow:
            if not uow.models.exists(name):
                return False

            uow.model_compartments.remove(name)
            uow.model_params.remove(name)
            uow.models.remove(name)
            uow.commit()
        return True
