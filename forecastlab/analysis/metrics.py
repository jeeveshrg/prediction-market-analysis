"""Forecasting metrics shared by ForecastLab analyses."""

from __future__ import annotations

import json

import pandas as pd


def probability_bucket(probability: float, bucket_size: int = 10) -> int:
    """Map a percentage probability into a lower-bound bucket."""
    bounded = min(max(float(probability), 0.0), 99.999)
    return int(bounded // bucket_size) * bucket_size


def brier_score(probabilities: pd.Series, outcomes: pd.Series) -> float:
    """Compute the binary Brier score."""
    if len(probabilities) == 0:
        return 0.0
    p = probabilities.astype(float) / 100.0
    y = outcomes.astype(float)
    return float(((p - y) ** 2).mean())


def expected_calibration_error(calibration: pd.DataFrame) -> float:
    """Compute count-weighted expected calibration error in percentage points."""
    if calibration.empty or calibration["count"].sum() == 0:
        return 0.0
    absolute_error = (calibration["actual_rate"] - calibration["mean_probability"]).abs()
    return float((absolute_error * calibration["count"]).sum() / calibration["count"].sum())


def calibration_table(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate probability/outcome rows into decile calibration buckets."""
    working = df.copy()
    working["bucket_low"] = working["probability"].map(probability_bucket)
    grouped = (
        working.groupby("bucket_low", as_index=False)
        .agg(
            count=("outcome", "size"),
            actual_rate=("outcome", lambda values: 100.0 * values.mean()),
            mean_probability=("probability", "mean"),
        )
        .sort_values("bucket_low")
    )
    grouped["bucket"] = grouped["bucket_low"].map(lambda value: f"{int(value)}-{int(value) + 10}%")
    return grouped[["bucket", "bucket_low", "count", "mean_probability", "actual_rate"]]


def encoded_resolution_status(outcome_prices: object) -> str:
    """Infer whether binary Polymarket outcome prices encode a terminal result."""
    if outcome_prices is None:
        return "invalid"
    try:
        prices = json.loads(outcome_prices) if isinstance(outcome_prices, str) else outcome_prices
        if not isinstance(prices, list) or len(prices) != 2:
            return "invalid"
        first, second = float(prices[0]), float(prices[1])
    except (TypeError, ValueError, json.JSONDecodeError):
        return "invalid"

    if (first > 0.99 and second < 0.01) or (first < 0.01 and second > 0.99):
        return "resolved"
    return "unresolved"
