"""Use case: import models from a parsed JSON dictionary."""

from dataclasses import dataclass
from datetime import date
from typing import TYPE_CHECKING

from application.dtos import (
    ArticleDto,
    CompartmentDto,
    DataDto,
    ModelInfoDto,
    ParamInfoDto,
    SituationDto,
)
from application.use_cases.create_model import CreateModelUseCase
from domain.errors import DuplicateError

if TYPE_CHECKING:
    from domain.unit_of_work import AbstractUnitOfWork


@dataclass
class ImportResult:
    """Result of importing models from a JSON dictionary.

    Attributes:
        inserted: Number of models successfully inserted.
        duplicated: Number of models skipped because they already exist.
        invalid: Number of models skipped due to validation or parse errors.
        total: Total number of model entries processed.
        inserted_names: Names of models successfully inserted.
        duplicated_names: Names of models skipped because they already exist.
        invalid_names: Names of models skipped due to validation or parse errors.
    """

    inserted: int = 0
    duplicated: int = 0
    invalid: int = 0
    total: int = 0
    inserted_names: list[str] = None
    duplicated_names: list[str] = None
    invalid_names: list[str] = None

    def __post_init__(self) -> None:
        if self.inserted_names is None:
            self.inserted_names = []
        if self.duplicated_names is None:
            self.duplicated_names = []
        if self.invalid_names is None:
            self.invalid_names = []

    @property
    def success(self) -> bool:
        """True if at least one model was inserted successfully."""
        return self.inserted > 0


class ImportModelsUseCase:
    """Imports one or more models from a parsed JSON dictionary.

    Mirrors the logic previously in ``scripts.import_from_json.JsonImporter``:
    each model entry in ``data["models"]`` is parsed into a
    :class:`~dtos.ModelInfoDto` and persisted via
    :class:`~application.use_cases.create_model.CreateModelUseCase`.
    """

    def __init__(self, uow: AbstractUnitOfWork) -> None:
        self.uow = uow

    def execute(self, data: dict) -> ImportResult:
        """Import every model described in ``data``.

        Each model is processed independently within its own transaction, so
        a failure on one model does not prevent the others from being
        inserted.

        Args:
            data: Parsed JSON dictionary with a ``"models"`` key containing
                a list of model entry dictionaries.

        Returns:
            An :class:`ImportResult` with counts of inserted, duplicated,
            invalid, and total models.
        """
        if "models" not in data:
            return ImportResult()

        create_model = CreateModelUseCase(self.uow)
        result = ImportResult()

        for model_data in data["models"]:
            result.total += 1
            model_name = model_data.get("name", "").strip() or f"model[{result.total - 1}]"
            try:
                model_info = self._parse_model_data(model_data)
                if create_model.execute(model_info):
                    result.inserted += 1
                    result.inserted_names.append(model_info.name)
                else:
                    result.invalid += 1
                    result.invalid_names.append(model_name)
            except DuplicateError:
                result.duplicated += 1
                result.duplicated_names.append(model_name)
            except Exception:
                result.invalid += 1
                result.invalid_names.append(model_name)

        return result

    # ------------------------------------------------------------------
    # Parsing helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_date(date_str: str) -> date:
        """Convert an ISO date string to a ``date`` object.

        Falls back to today's date when the string is unparseable.
        """
        try:
            return date.fromisoformat(date_str)
        except ValueError, TypeError:
            return date.today()

    def _parse_model_data(self, data: dict) -> ModelInfoDto:
        """Parse a single model entry dictionary into a :class:`ModelInfoDto`."""
        name = data.get("name", "").strip()
        if not name:
            raise ValueError("Model name is required")

        situation = SituationDto(
            name=data.get("situation", {}).get("name", "SIT_DEFAULT"),
            description=data.get("situation", {}).get("description", ""),
        )

        article = ArticleDto(
            name=data.get("article", {}).get("name", "ART_DEFAULT"),
            author=data.get("article", {}).get("author", "Unknown"),
            date=self._parse_date(data.get("article", {}).get("date", "2024-01-01")),
        )

        data_entry: DataDto | None = None
        if data.get("data"):
            dat = data["data"]
            data_entry = DataDto(
                name=dat.get("name", "DAT_DEFAULT"),
                place=dat.get("place", "Unknown"),
                date=self._parse_date(dat.get("date", "")),
                source=dat.get("source", ""),
            )

        compartments = [
            CompartmentDto(
                name=comp.get("name", "").strip(),
                expression=comp.get("expression", "").strip(),
            )
            for comp in data.get("compartments", [])
        ]

        params = [
            ParamInfoDto(
                name=param.get("name", "").strip(),
                linear=param.get("linear", False),
                symbol=param.get("symbol", "").strip(),
                meaning=param.get("meaning", "").strip(),
                min_value=param.get("min_value"),
                max_value=param.get("max_value"),
            )
            for param in data.get("params", [])
        ]

        return ModelInfoDto(
            name=name,
            compartments=compartments,
            params=params,
            situation=situation,
            article=article,
            data=data_entry,
        )
