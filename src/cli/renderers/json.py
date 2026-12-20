"""Machine-readable JSON output renderer.

Provides a consistent JSON output schema for AI agent consumption:

```json
{
  "meta": {
    "command": "list",
    "count": 2,
    "page": 1,
    "total": 20,
    "execution_time_ms": 12.3
  },
  "data": [...],
  "errors": null
}
```
"""

import json as _json
import time
from typing import Any


def _meta(command: str, count: int, page: int, total: int, start_time: float) -> dict[str, Any]:
    """Build the meta section of the JSON response."""
    import time as _time

    elapsed_ms = round((_time.time() - start_time) * 1000, 2)
    return {
        "command": command,
        "count": count,
        "page": page,
        "total": total,
        "execution_time_ms": elapsed_ms,
    }


def render_json_success(
    command: str,
    data: Any,
    page: int = 1,
    limit: int = 50,
    total: int | None = None,
) -> None:
    """Render a successful JSON response."""
    start_time = time.time()
    if total is None:
        total = len(data) if isinstance(data, list) else 1

    output = {
        "meta": _meta(command, len(data) if isinstance(data, list) else 1, page, total, start_time),
        "data": data,
        "errors": None,
    }
    print(_json.dumps(output, indent=2, ensure_ascii=False))


def render_json_list(
    command: str,
    models: list[Any],
    page: int,
    limit: int,
    total: int,
) -> None:
    """Render a list of models as JSON."""
    data = []
    for m in models:
        article = getattr(m, "article", None)
        item = {
            "name": m.name,
            "article": getattr(article, "name", None) if article else None,
            "date": str(getattr(article, "date", None)) if article else None,
        }
        data.append(item)

    render_json_list_raw(command=command, models=data, page=page, limit=limit, total=total)


def render_json_list_raw(
    command: str,
    models: list[dict[str, Any]],
    page: int,
    limit: int,
    total: int,
) -> None:
    """Render a raw list of model dicts as JSON."""
    start_time = time.time()
    output = {
        "meta": _meta(command, len(models), page, total, start_time),
        "data": models,
        "errors": None,
    }
    print(_json.dumps(output, indent=2, ensure_ascii=False))


def render_json_view(command: str, model_info: Any) -> None:
    """Render full model details as JSON."""
    start_time = time.time()

    data = {
        "name": model_info.name,
        "situation": {
            "name": model_info.situation.name,
            "description": model_info.situation.description,
        },
        "article": {
            "name": model_info.article.name,
            "author": model_info.article.author,
            "date": str(model_info.article.date),
        },
        "compartments": [
            {"name": c.name, "expression": c.expression} for c in model_info.compartments
        ],
        "params": [
            {
                "name": p.name,
                "linear": p.linear,
                "symbol": p.symbol,
                "meaning": p.meaning,
                "min_value": p.min_value,
                "max_value": p.max_value,
            }
            for p in model_info.params
        ],
    }
    if model_info.data:
        data["data"] = {
            "name": model_info.data.name,
            "place": model_info.data.place,
            "date": str(model_info.data.date),
            "source": model_info.data.source,
        }

    output = {
        "meta": _meta(command, 1, 1, 1, start_time),
        "data": data,
        "errors": None,
    }
    print(_json.dumps(output, indent=2, ensure_ascii=False))


def render_json_error(
    error_code: str,
    message: str,
    verbose: bool = False,
) -> None:
    """Render an error as JSON."""
    output = {
        "meta": {
            "command": "error",
            "count": 0,
            "page": 1,
            "total": 0,
            "execution_time_ms": 0,
        },
        "data": None,
        "errors": {
            "error_code": error_code,
            "message": message,
        },
    }
    if verbose:
        output["errors"]["verbose"] = message
    print(_json.dumps(output, indent=2, ensure_ascii=False))
