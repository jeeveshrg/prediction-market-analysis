"""Export helpers for small ForecastLab artifacts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def write_csv(df: pd.DataFrame, path: Path) -> Path:
    """Write a CSV file and return the destination path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path


def write_json(payload: dict[str, Any] | list[dict[str, Any]], path: Path) -> Path:
    """Write compact frontend-friendly JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    return path


def dataframe_records(df: pd.DataFrame, digits: int = 4) -> list[dict[str, Any]]:
    """Convert dataframe rows to JSON-safe records with rounded floats."""
    records = df.to_dict("records")
    for record in records:
        for key, value in list(record.items()):
            if isinstance(value, float):
                record[key] = round(value, digits)
    return records
