from pathlib import Path

import pandas as pd
import pytest

from forecastlab.analysis.exchange_comparison import compute_comparison
from forecastlab.analysis.exchange_comparison import sample_data as sample_exchange_data
from forecastlab.analysis.kalshi_calibration import compute_calibration
from forecastlab.analysis.kalshi_calibration import sample_data as sample_calibration_data
from forecastlab.analysis.kalshi_volatility import compute_volatility, sample_trades
from forecastlab.analysis.metrics import (
    brier_score,
    calibration_table,
    encoded_resolution_status,
    expected_calibration_error,
)
from forecastlab.analysis.polymarket_profile import compute_profile, sample_markets


def test_calibration_metrics() -> None:
    rows = pd.DataFrame({"probability": [20, 80], "outcome": [0, 1]})
    table = calibration_table(rows)

    assert list(table["bucket"]) == ["20-30%", "80-90%"]
    assert brier_score(rows["probability"], rows["outcome"]) == pytest.approx(0.04)
    assert expected_calibration_error(table) == 20.0
    assert encoded_resolution_status('["1", "0"]') == "resolved"
    assert encoded_resolution_status('["0.45", "0.55"]') == "unresolved"


def test_kalshi_calibration_sample() -> None:
    table, summary = compute_calibration(*sample_calibration_data())

    assert not table.empty
    assert summary["joined_trades"] == 8
    assert Path("kalshi_reliability_curve.png").suffix == ".png"


def test_kalshi_volatility_sample() -> None:
    table, summary = compute_volatility(sample_trades())

    assert "largest_abs_swing" in table.columns
    assert summary["markets_analyzed"] == 3


def test_polymarket_profile_sample() -> None:
    table, summary = compute_profile(sample_markets())

    assert "market_count" in set(table["metric"])
    assert "volume" in summary["columns_detected"]
    assert "resolved_price_encoded_count" in set(table["metric"])


def test_exchange_comparison_sample() -> None:
    table, summary = compute_comparison(*sample_exchange_data())

    assert "market_count" in set(table["metric"])
    assert "resolved_outcome_encoded_count" in set(table["metric"])
    assert summary["project"] == "ExchangeLens"
