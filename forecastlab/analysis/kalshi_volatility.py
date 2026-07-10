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

from forecastlab.utils.data_paths import duckdb_parquet_source, parquet_files, resolve_paths
from forecastlab.utils.export import dataframe_records, write_csv, write_json
from forecastlab.utils.validation import (
    ForecastLabDataError,
    emit_warnings,
    require_column_names,
    require_columns,
    require_files,
)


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
    require_files(trade_files, "Kalshi trades")
    return duckdb.connect().execute(f"SELECT * FROM {duckdb_parquet_source(trade_files)}").df()


def compute_volatility(trades: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, object]]:
    """Compute per-market movement and volatility summaries."""
    require_columns(trades, ["ticker", "yes_price", "created_time"], "Kalshi trades")
    working = trades.copy()
    working["yes_price"] = pd.to_numeric(working["yes_price"], errors="coerce")
    working["created_time"] = pd.to_datetime(working["created_time"], errors="coerce")
    working = working.dropna(subset=["ticker", "yes_price", "created_time"])
    working = working[working["yes_price"].between(1, 99)]
    sort_columns = ["ticker", "created_time"] + (["trade_id"] if "trade_id" in working.columns else [])
    working = working.sort_values(sort_columns)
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

    sparse_markets = int((summary["observations"] < 2).sum())
    warnings = [
        "Volatility uses observed trade prices, not full quote-book snapshots.",
        "Price-change volatility is not normalized for uneven time gaps between trades.",
    ]
    if sparse_markets:
        warnings.append(
            f"{sparse_markets} market(s) have fewer than two observations; movement metrics are incomplete for them."
        )
    payload = {
        "market": "kalshi",
        "markets_analyzed": int(summary["ticker"].nunique()),
        "trade_observations": int(len(working)),
        "top_movers": dataframe_records(summary.head(25), digits=2),
        "markets_with_fewer_than_two_observations": sparse_markets,
        "price_unit": "cents",
        "warnings": warnings,
    }
    return summary, payload


def compute_volatility_from_parquet(trade_files: list[Path]) -> tuple[pd.DataFrame, dict[str, object]]:
    """Aggregate real-data price movement in DuckDB without materializing every trade."""
    require_files(trade_files, "Kalshi trades")
    con = duckdb.connect()
    source = duckdb_parquet_source(trade_files)
    columns = set(con.execute(f"DESCRIBE SELECT * FROM {source}").df()["column_name"])
    require_column_names(columns, ["ticker", "yes_price", "created_time"], "Kalshi trades")
    tie_breaker = "CAST(trade_id AS VARCHAR)" if "trade_id" in columns else "CAST(yes_price AS VARCHAR)"
    warnings = [
        "Volatility uses observed trade prices, not full quote-book snapshots.",
        "Price-change volatility is not normalized for uneven time gaps between trades.",
    ]
    if "trade_id" not in columns:
        warnings.append("Same-timestamp trade ordering uses price because `trade_id` is unavailable.")
    con.execute(
        f"""
        CREATE TEMP VIEW valid_trades AS
        SELECT
            CAST(ticker AS VARCHAR) AS ticker,
            try_cast(yes_price AS DOUBLE) AS yes_price,
            try_cast(created_time AS TIMESTAMP) AS created_time,
            {tie_breaker} AS tie_breaker
        FROM {source}
        WHERE ticker IS NOT NULL
          AND try_cast(yes_price AS DOUBLE) BETWEEN 1 AND 99
          AND try_cast(created_time AS TIMESTAMP) IS NOT NULL
        """
    )
    con.execute(
        """
        CREATE TEMP VIEW ordered_trades AS
        SELECT *,
            yes_price - lag(yes_price) OVER (
                PARTITION BY ticker ORDER BY created_time, tie_breaker
            ) AS price_change
        FROM valid_trades
        """
    )
    summary = con.execute(
        """
        SELECT
            ticker,
            count(*) AS observations,
            first(yes_price ORDER BY created_time, tie_breaker) AS first_price,
            last(yes_price ORDER BY created_time, tie_breaker) AS last_price,
            min(yes_price) AS min_price,
            max(yes_price) AS max_price,
            avg(yes_price) AS mean_price,
            stddev_samp(price_change) AS volatility,
            max(abs(price_change)) AS largest_abs_swing
        FROM ordered_trades
        GROUP BY ticker
        """
    ).df()
    if summary.empty:
        raise ForecastLabDataError("No valid Kalshi trade timestamps and yes_price values found.")
    summary["net_change"] = summary["last_price"] - summary["first_price"]
    summary["price_range"] = summary["max_price"] - summary["min_price"]
    summary = summary.fillna({"volatility": 0.0, "largest_abs_swing": 0.0}).sort_values(
        ["largest_abs_swing", "price_range"], ascending=False
    )
    sparse_markets = int((summary["observations"] < 2).sum())
    if sparse_markets:
        warnings.append(
            f"{sparse_markets} market(s) have fewer than two observations; movement metrics are incomplete for them."
        )
    payload = {
        "market": "kalshi",
        "markets_analyzed": int(len(summary)),
        "trade_observations": int(summary["observations"].sum()),
        "markets_with_fewer_than_two_observations": sparse_markets,
        "price_unit": "cents",
        "top_movers": dataframe_records(summary.head(25), digits=2),
        "warnings": warnings,
    }
    return summary, payload


def run(
    data_root: str | Path = "data",
    sample: bool = False,
    output_dir: str | Path | None = None,
) -> dict[str, Path]:
    """Run Kalshi volatility and export compact artifacts."""
    paths = resolve_paths(data_root, output_dir)
    if sample:
        table, payload = compute_volatility(sample_trades())
    else:
        table, payload = compute_volatility_from_parquet(parquet_files(paths.kalshi_trades))
    payload["sample_mode"] = sample
    emit_warnings(payload["warnings"])
    return {
        "csv": write_csv(table, paths.outputs / "kalshi_volatility_top_movers.csv"),
        "json": write_json(payload, paths.outputs / "kalshi_volatility.json"),
        "frontend_json": write_json(payload, paths.frontend_data / "volatility_summary.json"),
    }


def main() -> None:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description="Compute ForecastLab Kalshi volatility outputs.")
    parser.add_argument("--data-root", default="data", help="Dataset root, default: data")
    parser.add_argument("--output-dir", help="Analysis artifact directory, default: forecastlab/outputs")
    parser.add_argument("--sample", action="store_true", help="Run against small mock data.")
    args = parser.parse_args()
    try:
        outputs = run(args.data_root, args.sample, args.output_dir)
    except ForecastLabDataError as exc:
        raise SystemExit(f"ForecastLab data error: {exc}") from exc
    for label, path in outputs.items():
        print(f"{label}: {path}")


if __name__ == "__main__":
    main()
