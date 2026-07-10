import json
from pathlib import Path

import pandas as pd
import pytest

from forecastlab.analysis.exchange_comparison import compute_comparison
from forecastlab.analysis.exchange_comparison import sample_data as sample_exchange_data
from forecastlab.analysis.kalshi_calibration import compute_calibration, compute_calibration_from_parquet
from forecastlab.analysis.kalshi_calibration import sample_data as sample_calibration_data
from forecastlab.analysis.kalshi_volatility import compute_volatility, compute_volatility_from_parquet, sample_trades
from forecastlab.analysis.polymarket_profile import compute_profile, sample_markets
from forecastlab.utils.export import write_json
from forecastlab.utils.metrics import (
    brier_score,
    calibration_table,
    encoded_resolution_status,
    expected_calibration_error,
)
from forecastlab.utils.validation import boolean_series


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
    assert "inferred_resolved_count" in set(table["metric"])
    assert "invalid_outcome_price_count" in set(table["metric"])


def test_polymarket_profile_without_outcome_prices() -> None:
    table, summary = compute_profile(pd.DataFrame({"id": ["pm1"], "closed": [False]}))

    assert "invalid_outcome_price_count" not in set(table["metric"])
    assert any("outcome_prices" in warning for warning in summary["warnings"])


def test_exchange_comparison_sample() -> None:
    table, summary = compute_comparison(*sample_exchange_data())

    assert "market_count" in set(table["metric"])
    assert "resolved_outcome_encoded_count" in set(table["metric"])
    assert summary["project"] == "ExchangeLens"
    assert {item["metric"] for item in summary["unsupported_metrics"]} == {
        "cross_exchange_calibration",
        "cross_exchange_volatility",
    }


def test_duckdb_real_data_paths(tmp_path: Path) -> None:
    markets, calibration_trades = sample_calibration_data()
    market_file = tmp_path / "markets.parquet"
    calibration_file = tmp_path / "calibration_trades.parquet"
    volatility_file = tmp_path / "volatility_trades.parquet"
    markets.to_parquet(market_file)
    calibration_trades.to_parquet(calibration_file)
    sample_trades().to_parquet(volatility_file)

    calibration, calibration_summary = compute_calibration_from_parquet([market_file], [calibration_file])
    volatility, volatility_summary = compute_volatility_from_parquet([volatility_file])

    assert calibration["count"].sum() == 8
    assert calibration_summary["joined_markets"] == 4
    assert len(volatility) == 3
    assert volatility_summary["trade_observations"] == 8


def test_strict_json_and_boolean_coercion(tmp_path: Path) -> None:
    destination = write_json({"missing": float("nan")}, tmp_path / "summary.json")

    assert json.loads(destination.read_text()) == {"missing": None}
    assert boolean_series(pd.Series([True, False, "true", "false", 1, 0])).tolist() == [
        True,
        False,
        True,
        False,
        True,
        False,
    ]
