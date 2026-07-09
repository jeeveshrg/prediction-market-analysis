"""Kalshi volatility analysis for ForecastLab.

Usage:
    uv run python forecastlab/analysis/kalshi_volatility.py --sample
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import duckdb
import pandas as pd

if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parents[2]))

from forecastlab.analysis.data_paths import parquet_files, resolve_paths
from forecastlab.analysis.export import dataframe_records, write_csv, write_json
from forecastlab.analysis.validation import ForecastLabDataError, require_columns, require_files


def sample_trades() -> pd.DataFrame:
    """Return mock Kalshi trades with price paths."""
    return pd.DataFrame(
        [
            {"ticker": "SAMPLE-POLICY-1", "yes_price": 52, "created_time": "2026-01-01T09:00:00"},
            {"ticker": "SAMPLE-POLICY-1", "yes_price": 64, "created_time": "2026-01-01T12:00:00"},
            {"ticker": "SAMPLE-POLICY-1", "yes_price": 79, "created_time": "2026-01-02T09:00:00"},
            {"ticker": "SAMPLE-MACRO-1", "yes_price": 71, "created_time": "2026-01-01T10:00:00"},
            {"ticker": "SAMPLE-MACRO-1", "yes_price": 43, "created_time": "2026-01-01T15:00:00"},
            {"ticker": "SAMPLE-MACRO-1", "yes_price": 37, "created_time": "2026-01-02T11:00:00"},
            {"ticker": "SAMPLE-WEATHER-1", "yes_price": 18, "created_time": "2026-01-01T08:00:00"},
            {"ticker": "SAMPLE-WEATHER-1", "yes_price": 24, "created_time": "2026-01-02T08:00:00"},
        ]
    )


def load_trades(data_root: str | Path, sample: bool) -> pd.DataFrame:
    """Load Kalshi trades from parquet or sample fixtures."""
    if sample:
        return sample_trades()

    paths = resolve_paths(data_root)
    trade_files = parquet_files(paths.kalshi_trades)
    require_files(trade_files, "Kalshi trades", sample)
    return duckdb.connect().execute(f"SELECT * FROM '{paths.kalshi_trades}/*.parquet'").df()


def compute_volatility(trades: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, object]]:
    """Compute per-market movement and volatility summaries."""
    require_columns(trades, ["ticker", "yes_price", "created_time"], "Kalshi trades")
    working = trades.copy()
    working["yes_price"] = pd.to_numeric(working["yes_price"], errors="coerce")
    working["created_time"] = pd.to_datetime(working["created_time"], errors="coerce")
    working = working.dropna(subset=["ticker", "yes_price", "created_time"]).sort_values(["ticker", "created_time"])
    if working.empty:
        raise ForecastLabDataError("No valid Kalshi trade timestamps and yes_price values found.")

    working["price_change"] = working.groupby("ticker")["yes_price"].diff()
    summary = (
        working.groupby("ticker")
        .agg(
            observations=("yes_price", "size"),
            first_price=("yes_price", "first"),
            last_price=("yes_price", "last"),
            min_price=("yes_price", "min"),
            max_price=("yes_price", "max"),
            mean_price=("yes_price", "mean"),
            volatility=("price_change", "std"),
            largest_abs_swing=("price_change", lambda values: values.abs().max()),
        )
        .reset_index()
    )
    summary["net_change"] = summary["last_price"] - summary["first_price"]
    summary["price_range"] = summary["max_price"] - summary["min_price"]
    summary = summary.fillna({"volatility": 0.0, "largest_abs_swing": 0.0}).sort_values(
        ["largest_abs_swing", "price_range"], ascending=False
    )

    payload = {
        "market": "kalshi",
        "markets_analyzed": int(summary["ticker"].nunique()),
        "trade_observations": int(len(working)),
        "top_movers": dataframe_records(summary.head(25), digits=2),
        "warnings": [
            "Volatility is computed from observed trade prices, not full quote-book snapshots.",
            "Sparse markets may show low volatility because they have few observed trades.",
        ],
    }
    return summary, payload


def run(data_root: str | Path = "data", sample: bool = False) -> dict[str, Path]:
    """Run Kalshi volatility and export compact artifacts."""
    paths = resolve_paths(data_root)
    table, payload = compute_volatility(load_trades(data_root, sample))
    payload["sample_mode"] = sample
    return {
        "csv": write_csv(table, paths.outputs / "kalshi_volatility_top_movers.csv"),
        "json": write_json(payload, paths.outputs / "kalshi_volatility.json"),
        "frontend_json": write_json(payload, paths.frontend_data / "volatility_summary.json"),
    }


def main() -> None:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description="Compute ForecastLab Kalshi volatility outputs.")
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
