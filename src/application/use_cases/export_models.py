"""Use case: export all models with full details, or a selected subset."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from domain.models.model_info import ModelInfo as DomainModelInfo
    from domain.unit_of_work import AbstractUnitOfWork


@dataclass
class ExportResult:
    """Result of an export operation.

    Attributes:
        models: List of successfully exported model aggregates.
        warnings: Warning messages for models that were skipped (not found).
    """

    models: list[DomainModelInfo]
    warnings: list[str]

    @property
    def success(self) -> bool:
        """True if all requested models were found (no warnings)."""
        return len(self.warnings) == 0

    @property
    def count(self) -> int:
        """Number of successfully exported models."""
        return len(self.models)


class ExportModelsUseCase:
    """Returns the full aggregate for every model in the system, or a selected subset."""

    def __init__(self, uow: AbstractUnitOfWork) -> None:
        self.uow = uow

    def execute(self, names: list[str] | None = None) -> ExportResult:
        """Return full details for all models or a selected subset.

        Args:
            names: Optional list of model names to export. If None, exports all models.
                If provided, exports only the named models. Missing models are skipped
                with a warning. The list should be pre-validated and deduplicated
                by the caller (CLI layer).

        Returns:
            An :class:`ExportResult` containing the models and any warnings.
        """
        warnings: list[str] = []

        with self.uow as uow:
            if names is None:
                models = uow.models.find_filtered(None)
                return ExportResult(
                    models=[uow.models.get_full(m.name) for m in models],
                    warnings=warnings,
                )

            result: list[DomainModelInfo] = []
            for name in names:
                try:
                    model_info = uow.models.get_full(name)
                    result.append(model_info)
                except Exception as exc:  # Domain NotFoundError or other
                    warnings.append(f"Model '{name}' not found, skipping: {exc}")

            return ExportResult(models=result, warnings=warnings)
