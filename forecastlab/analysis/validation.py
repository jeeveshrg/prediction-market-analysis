"""Schema validation helpers for ForecastLab analyses."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

import pandas as pd


class ForecastLabDataError(RuntimeError):
    """Raised when an analysis cannot run against the available dataset."""


def require_files(files: list[Path], label: str, sample: bool) -> None:
    """Raise a helpful error when required files are missing outside sample mode."""
    if files or sample:
        return
    raise ForecastLabDataError(
        f"No parquet files found for {label}. Run with --sample for mock data, "
        "or download/extract the dataset with `make setup`."
    )


def require_columns(df: pd.DataFrame, columns: Iterable[str], label: str) -> None:
    """Validate that a dataframe contains all required columns."""
    missing = sorted(set(columns) - set(df.columns))
    if missing:
        raise ForecastLabDataError(f"{label} is missing required columns: {', '.join(missing)}")


def optional_columns(df: pd.DataFrame, columns: Iterable[str]) -> list[str]:
    """Return the optional columns present in a dataframe."""
    return [column for column in columns if column in df.columns]
