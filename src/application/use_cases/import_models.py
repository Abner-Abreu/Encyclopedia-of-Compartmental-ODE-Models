"""Use case: import models from a parsed JSON dictionary."""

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

if TYPE_CHECKING:
    from domain.unit_of_work import AbstractUnitOfWork


class ImportModelsUseCase:
    """Imports one or more models from a parsed JSON dictionary.

    Mirrors the logic previously in ``scripts.import_from_json.JsonImporter``:
    each model entry in ``data["models"]`` is parsed into a
    :class:`~dtos.ModelInfoDto` and persisted via
    :class:`~application.use_cases.create_model.CreateModelUseCase`.
    """

    def __init__(self, uow: AbstractUnitOfWork) -> None:
        self.uow = uow

    def execute(self, data: dict) -> bool:
        """Import every model described in ``data``.

        Args:
            data: Parsed JSON dictionary with a ``"models"`` key containing
                a list of model entry dictionaries.

        Returns:
            ``True`` when every model imported successfully, ``False`` when
            any model failed.
        """
        if "models" not in data:
            return False

        create_model = CreateModelUseCase(self.uow)
        success_count = 0
        error_count = 0

        for model_data in data["models"]:
            try:
                model_info = self._parse_model_data(model_data)
                if create_model.execute(model_info):
                    success_count += 1
                else:
                    error_count += 1
            except Exception:
                error_count += 1

        return error_count == 0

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
