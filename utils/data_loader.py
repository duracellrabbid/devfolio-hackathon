from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class DataLoadError(RuntimeError):
    pass


def load_json_file(path: Path) -> Any:
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except FileNotFoundError as exc:
        raise DataLoadError(f"Data file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise DataLoadError(f"Invalid JSON in file: {path}") from exc
