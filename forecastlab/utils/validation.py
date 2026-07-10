"""Schema validation and warning helpers for ForecastLab analyses."""

from __future__ import annotations

import sys
from collections.abc import Iterable
from pathlib import Path

import pandas as pd


class ForecastLabDataError(RuntimeError):
    """Raised when an analysis cannot run against the available dataset."""


def require_files(files: list[Path], label: str) -> None:
    """Raise a helpful error when required parquet files are missing."""
    if files:
        return
    raise ForecastLabDataError(
        f"No parquet files found for {label}. Run with --sample for deterministic sample data, "
        "or download/extract the dataset with `make setup`."
    )


def require_columns(df: pd.DataFrame, columns: Iterable[str], label: str) -> None:
    """Validate that a dataframe contains all required columns."""
    missing = sorted(set(columns) - set(df.columns))
    if missing:
        raise ForecastLabDataError(f"{label} is missing required columns: {', '.join(missing)}")


def require_column_names(available: Iterable[str], required: Iterable[str], label: str) -> None:
    """Validate required names without materializing a dataframe."""
    missing = sorted(set(required) - set(available))
    if missing:
        raise ForecastLabDataError(f"{label} is missing required columns: {', '.join(missing)}")


def optional_columns(df: pd.DataFrame, columns: Iterable[str]) -> list[str]:
    """Return the optional columns present in a dataframe."""
    return [column for column in columns if column in df.columns]


def boolean_series(values: pd.Series) -> pd.Series:
    """Coerce common bool/string/integer encodings without treating 'false' as true."""
    mapping = {
        "true": True,
        "false": False,
        "1": True,
        "0": False,
        "yes": True,
        "no": False,
    }
    return values.map(lambda value: mapping.get(str(value).strip().lower()) if pd.notna(value) else None)


def emit_warnings(warnings: Iterable[str]) -> None:
    """Print analysis caveats to stderr so skipped metrics are visible in CLI runs."""
    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
