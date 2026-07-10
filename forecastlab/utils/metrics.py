"""Forecasting metrics shared by ForecastLab analyses."""

from __future__ import annotations

import json

import pandas as pd


def probability_bucket(probability: float, bucket_size: int = 10) -> int:
    """Map a percentage probability into a lower-bound bucket."""
    bounded = min(max(float(probability), 0.0), 99.999)
    return int(bounded // bucket_size) * bucket_size


def brier_score(probabilities: pd.Series, outcomes: pd.Series) -> float:
    """Compute the binary Brier score for percentage probabilities."""
    if probabilities.empty:
        return 0.0
    probability = probabilities.astype(float) / 100.0
    outcome = outcomes.astype(float)
    return float(((probability - outcome) ** 2).mean())


def expected_calibration_error(calibration: pd.DataFrame) -> float:
    """Compute observation-weighted calibration error in percentage points."""
    if calibration.empty or calibration["count"].sum() == 0:
        return 0.0
    absolute_error = (calibration["actual_rate"] - calibration["mean_probability"]).abs()
    return float((absolute_error * calibration["count"]).sum() / calibration["count"].sum())


def calibration_table(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate probability/outcome observations into 10-point buckets."""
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


def parse_json_array(value: object) -> list[object] | None:
    """Parse a JSON/list-like field and return ``None`` for invalid values."""
    if value is None:
        return None
    try:
        parsed = json.loads(value) if isinstance(value, str) else value
    except (TypeError, json.JSONDecodeError):
        return None
    return parsed if isinstance(parsed, list) else None


def encoded_resolution_status(outcome_prices: object) -> str:
    """Infer whether binary Polymarket prices encode a terminal-looking result."""
    prices = parse_json_array(outcome_prices)
    if prices is None or len(prices) != 2:
        return "invalid"
    try:
        first, second = float(prices[0]), float(prices[1])
    except (TypeError, ValueError):
        return "invalid"
    if not (0.0 <= first <= 1.0 and 0.0 <= second <= 1.0):
        return "invalid"
    if (first > 0.99 and second < 0.01) or (first < 0.01 and second > 0.99):
        return "resolved"
    return "unresolved"
