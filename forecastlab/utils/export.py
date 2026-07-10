"""Strict CSV and JSON export helpers for ForecastLab artifacts."""

from __future__ import annotations

import json
import math
from datetime import date, datetime
from numbers import Integral, Real
from pathlib import Path
from typing import Any

import pandas as pd


def _json_safe(value: Any) -> Any:
    """Convert pandas/numpy values and non-finite floats to strict JSON values."""
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if value is None or isinstance(value, (str, bool)):
        return value
    if isinstance(value, Integral):
        return int(value)
    if isinstance(value, Real):
        numeric = float(value)
        return numeric if math.isfinite(numeric) else None
    if isinstance(value, (date, datetime, pd.Timestamp)):
        return value.isoformat()
    if isinstance(value, Path):
        return str(value)
    if pd.isna(value):
        return None
    return value


def write_csv(df: pd.DataFrame, path: Path) -> Path:
    """Write a CSV file and return the destination path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path


def write_json(payload: dict[str, Any] | list[dict[str, Any]], path: Path) -> Path:
    """Write strict, frontend-safe JSON and return the destination path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_json_safe(payload), allow_nan=False, indent=2, sort_keys=True) + "\n")
    return path


def dataframe_records(df: pd.DataFrame, digits: int = 4) -> list[dict[str, Any]]:
    """Convert dataframe rows to JSON-safe records with rounded floats."""
    records = df.to_dict("records")
    for record in records:
        for key, value in list(record.items()):
            if isinstance(value, Real) and not isinstance(value, (bool, Integral)):
                numeric = float(value)
                record[key] = round(numeric, digits) if math.isfinite(numeric) else None
    return _json_safe(records)
