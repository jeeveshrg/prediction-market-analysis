"""Kalshi calibration analysis for ForecastLab.

Usage:
    uv run python forecastlab/analysis/kalshi_calibration.py --sample
    uv run python forecastlab/analysis/kalshi_calibration.py --data-root data
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parents[2]))

from forecastlab.analysis.data_paths import parquet_files, resolve_paths
from forecastlab.analysis.export import dataframe_records, write_csv, write_json
from forecastlab.analysis.metrics import brier_score, calibration_table, expected_calibration_error
from forecastlab.analysis.validation import ForecastLabDataError, require_columns, require_files


def sample_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return small mock Kalshi market and trade data for UI development."""
    markets = pd.DataFrame(
        [
            {"ticker": "SAMPLE-POLICY-1", "status": "finalized", "result": "yes", "title": "Policy passes"},
            {"ticker": "SAMPLE-MACRO-1", "status": "finalized", "result": "no", "title": "CPI above threshold"},
            {"ticker": "SAMPLE-WEATHER-1", "status": "finalized", "result": "yes", "title": "Rainfall exceeds line"},
            {"ticker": "SAMPLE-ELECTION-1", "status": "finalized", "result": "no", "title": "Candidate wins"},
        ]
    )
    trades = pd.DataFrame(
        [
            {"trade_id": "t1", "ticker": "SAMPLE-POLICY-1", "yes_price": 72, "created_time": "2026-01-01"},
            {"trade_id": "t2", "ticker": "SAMPLE-POLICY-1", "yes_price": 81, "created_time": "2026-01-02"},
            {"trade_id": "t3", "ticker": "SAMPLE-MACRO-1", "yes_price": 68, "created_time": "2026-01-01"},
            {"trade_id": "t4", "ticker": "SAMPLE-MACRO-1", "yes_price": 34, "created_time": "2026-01-02"},
            {"trade_id": "t5", "ticker": "SAMPLE-WEATHER-1", "yes_price": 45, "created_time": "2026-01-03"},
            {"trade_id": "t6", "ticker": "SAMPLE-WEATHER-1", "yes_price": 54, "created_time": "2026-01-04"},
            {"trade_id": "t7", "ticker": "SAMPLE-ELECTION-1", "yes_price": 22, "created_time": "2026-01-02"},
            {"trade_id": "t8", "ticker": "SAMPLE-ELECTION-1", "yes_price": 39, "created_time": "2026-01-03"},
        ]
    )
    return markets, trades


def load_data(data_root: str | Path, sample: bool) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load Kalshi markets and trades from parquet files or sample fixtures."""
    if sample:
        return sample_data()

    paths = resolve_paths(data_root)
    market_files = parquet_files(paths.kalshi_markets)
    trade_files = parquet_files(paths.kalshi_trades)
    require_files(market_files, "Kalshi markets", sample)
    require_files(trade_files, "Kalshi trades", sample)

    con = duckdb.connect()
    markets = con.execute(f"SELECT * FROM '{paths.kalshi_markets}/*.parquet'").df()
    trades = con.execute(f"SELECT * FROM '{paths.kalshi_trades}/*.parquet'").df()
    return markets, trades


def compute_calibration(markets: pd.DataFrame, trades: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, object]]:
    """Join resolved markets to trades and compute calibration metrics."""
    require_columns(markets, ["ticker", "status", "result"], "Kalshi markets")
    require_columns(trades, ["ticker", "yes_price"], "Kalshi trades")

    resolved = markets[(markets["status"] == "finalized") & (markets["result"].isin(["yes", "no"]))]
    joined = trades.merge(resolved[["ticker", "result"]], on="ticker", how="inner")
    if joined.empty:
        raise ForecastLabDataError("No Kalshi trades joined to finalized yes/no markets.")

    joined["probability"] = pd.to_numeric(joined["yes_price"], errors="coerce")
    joined = joined[joined["probability"].between(1, 99)]
    joined["outcome"] = (joined["result"] == "yes").astype(int)
    if joined.empty:
        raise ForecastLabDataError("No valid Kalshi yes_price values remained after filtering.")

    table = calibration_table(joined[["probability", "outcome"]])
    summary = {
        "market": "kalshi",
        "sample_mode": False,
        "resolved_markets": int(resolved["ticker"].nunique()),
        "joined_trades": int(len(joined)),
        "brier_score": round(brier_score(joined["probability"], joined["outcome"]), 4),
        "expected_calibration_error": round(expected_calibration_error(table), 2),
        "buckets": dataframe_records(table, digits=2),
        "warnings": [
            "Uses trade yes_price as the probability signal; quote snapshots would measure displayed market confidence differently.",
            "Trades without a finalized yes/no outcome are excluded.",
        ],
    }
    return table, summary


def save_figure(table: pd.DataFrame, path: Path) -> Path:
    """Generate a reliability curve PNG."""
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot([0, 100], [0, 100], color="#111111", linewidth=1.2, linestyle="--", label="Perfect calibration")
    ax.plot(
        table["mean_probability"],
        table["actual_rate"],
        color="#1f77b4",
        marker="o",
        linewidth=2,
        label="Observed",
    )
    ax.set_title("Kalshi Reliability Curve")
    ax.set_xlabel("Mean implied probability (%)")
    ax.set_ylabel("Actual yes outcome rate (%)")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.grid(axis="both", color="#DDDDDD", linewidth=0.6)
    ax.legend(loc="upper left")
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return path


def run(data_root: str | Path = "data", sample: bool = False) -> dict[str, Path]:
    """Run Kalshi calibration and write CSV, JSON, frontend JSON, and PNG outputs."""
    paths = resolve_paths(data_root)
    table, summary = compute_calibration(*load_data(data_root, sample))
    summary["sample_mode"] = sample
    outputs = {
        "csv": write_csv(table, paths.outputs / "kalshi_calibration.csv"),
        "json": write_json(summary, paths.outputs / "kalshi_calibration.json"),
        "frontend_json": write_json(summary, paths.frontend_data / "calibration_summary.json"),
        "png": save_figure(table, paths.outputs / "kalshi_reliability_curve.png"),
    }
    return outputs


def main() -> None:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description="Compute ForecastLab Kalshi calibration outputs.")
    parser.add_argument("--data-root", default="data", help="Dataset root, default: data")
    parser.add_argument("--sample", action="store_true", help="Run against small mock data.")
    args = parser.parse_args()

    try:
        outputs = run(args.data_root, args.sample)
    except ForecastLabDataError as exc:
        raise SystemExit(f"ForecastLab data error: {exc}") from exc

    for label, path in outputs.items():
        print(f"{label}: {path}")


if __name__ == "__main__":
    main()
