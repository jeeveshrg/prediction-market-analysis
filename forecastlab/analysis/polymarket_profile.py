"""Polymarket dataset profile for ForecastLab frontend data.

Usage:
    uv run python forecastlab/analysis/polymarket_profile.py --sample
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
from forecastlab.analysis.metrics import encoded_resolution_status
from forecastlab.analysis.validation import ForecastLabDataError, optional_columns, require_files


def sample_markets() -> pd.DataFrame:
    """Return mock Polymarket market metadata."""
    return pd.DataFrame(
        [
            {
                "id": "pm1",
                "question": "Will policy pass?",
                "outcome_prices": '["1", "0"]',
                "volume": 120000.0,
                "liquidity": 18000.0,
                "active": False,
                "closed": True,
            },
            {
                "id": "pm2",
                "question": "Will inflation fall?",
                "outcome_prices": '["0.42", "0.58"]',
                "volume": 82000.0,
                "liquidity": 9000.0,
                "active": True,
                "closed": False,
            },
            {
                "id": "pm3",
                "question": "Will team win?",
                "outcome_prices": '["0", "1"]',
                "volume": 250000.0,
                "liquidity": 44000.0,
                "active": False,
                "closed": True,
            },
        ]
    )


def load_markets(data_root: str | Path, sample: bool) -> pd.DataFrame:
    """Load Polymarket markets from parquet or sample data."""
    if sample:
        return sample_markets()
    paths = resolve_paths(data_root)
    market_files = parquet_files(paths.polymarket_markets)
    require_files(market_files, "Polymarket markets", sample)
    return duckdb.connect().execute(f"SELECT * FROM '{paths.polymarket_markets}/*.parquet'").df()


def compute_profile(markets: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, object]]:
    """Compute dataset profile summary using columns that exist."""
    if markets.empty:
        raise ForecastLabDataError("Polymarket markets table is empty.")

    present = optional_columns(
        markets,
        ["id", "volume", "liquidity", "active", "closed", "category", "outcome_prices", "end_date", "created_at"],
    )
    profile_rows = [{"metric": "market_count", "value": int(len(markets)), "notes": "Rows in Polymarket markets data."}]

    if "closed" in markets.columns:
        closed_count = int(markets["closed"].fillna(False).astype(bool).sum())
        profile_rows.append(
            {"metric": "closed_count", "value": closed_count, "notes": "Closed markets, not necessarily resolved."}
        )
        profile_rows.append(
            {
                "metric": "open_or_active_count",
                "value": int(len(markets) - closed_count),
                "notes": "Rows not marked closed.",
            }
        )
    if "volume" in markets.columns:
        volume = pd.to_numeric(markets["volume"], errors="coerce")
        profile_rows.append(
            {"metric": "total_volume", "value": float(volume.sum()), "notes": "Sum of available volume field."}
        )
        profile_rows.append(
            {"metric": "median_volume", "value": float(volume.median()), "notes": "Median available volume field."}
        )
    if "liquidity" in markets.columns:
        liquidity = pd.to_numeric(markets["liquidity"], errors="coerce")
        profile_rows.append(
            {
                "metric": "median_liquidity",
                "value": float(liquidity.median()),
                "notes": "Median current liquidity field.",
            }
        )
    if "outcome_prices" in markets.columns:
        resolution_status = markets["outcome_prices"].map(encoded_resolution_status)
        profile_rows.append(
            {
                "metric": "resolved_price_encoded_count",
                "value": int((resolution_status == "resolved").sum()),
                "notes": "Binary outcome_prices rows with one side near 1 and the other near 0.",
            }
        )
        profile_rows.append(
            {
                "metric": "unresolved_price_encoded_count",
                "value": int((resolution_status == "unresolved").sum()),
                "notes": "Rows with parseable binary outcome prices that do not encode terminal resolution.",
            }
        )
        profile_rows.append(
            {
                "metric": "invalid_outcome_price_count",
                "value": int((resolution_status == "invalid").sum()),
                "notes": "Rows where outcome_prices cannot be parsed as a binary price array.",
            }
        )
    if "category" in markets.columns:
        category_counts = markets["category"].fillna("unknown").value_counts().head(20)
        for category, count in category_counts.items():
            profile_rows.append(
                {"metric": f"category:{category}", "value": int(count), "notes": "Top category distribution."}
            )

    table = pd.DataFrame(profile_rows)
    payload = {
        "market": "polymarket",
        "columns_detected": present,
        "metrics": dataframe_records(table, digits=2),
        "warnings": [
            "Category distribution is exported only when a category column exists.",
            "Closed markets are not automatically equivalent to resolved markets.",
        ],
    }
    return table, payload


def run(data_root: str | Path = "data", sample: bool = False) -> dict[str, Path]:
    """Run Polymarket profile export."""
    paths = resolve_paths(data_root)
    table, payload = compute_profile(load_markets(data_root, sample))
    payload["sample_mode"] = sample
    return {
        "csv": write_csv(table, paths.outputs / "polymarket_profile.csv"),
        "json": write_json(payload, paths.outputs / "polymarket_profile.json"),
        "frontend_json": write_json(payload, paths.frontend_data / "dataset_profile.json"),
    }


def main() -> None:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description="Compute ForecastLab Polymarket profile outputs.")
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
