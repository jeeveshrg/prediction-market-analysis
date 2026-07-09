"""ExchangeLens comparison summary for Kalshi and Polymarket.

Usage:
    uv run python forecastlab/analysis/exchange_comparison.py --sample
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
from forecastlab.analysis.validation import ForecastLabDataError, require_files


def sample_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return mock Kalshi and Polymarket markets for comparison UI work."""
    kalshi = pd.DataFrame(
        [
            {"ticker": "K1", "status": "finalized", "volume": 15000, "open_interest": 2000, "result": "yes"},
            {"ticker": "K2", "status": "open", "volume": 8000, "open_interest": 1100, "result": ""},
            {"ticker": "K3", "status": "finalized", "volume": 24000, "open_interest": 5000, "result": "no"},
        ]
    )
    polymarket = pd.DataFrame(
        [
            {
                "id": "P1",
                "closed": True,
                "active": False,
                "outcome_prices": '["1", "0"]',
                "volume": 150000.0,
                "liquidity": 26000.0,
            },
            {
                "id": "P2",
                "closed": False,
                "active": True,
                "outcome_prices": '["0.44", "0.56"]',
                "volume": 41000.0,
                "liquidity": 7000.0,
            },
            {
                "id": "P3",
                "closed": True,
                "active": False,
                "outcome_prices": '["0", "1"]',
                "volume": 88000.0,
                "liquidity": 11000.0,
            },
        ]
    )
    return kalshi, polymarket


def load_markets(data_root: str | Path, sample: bool) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load market metadata for both exchanges."""
    if sample:
        return sample_data()

    paths = resolve_paths(data_root)
    kalshi_files = parquet_files(paths.kalshi_markets)
    polymarket_files = parquet_files(paths.polymarket_markets)
    require_files(kalshi_files, "Kalshi markets", sample)
    require_files(polymarket_files, "Polymarket markets", sample)
    con = duckdb.connect()
    kalshi = con.execute(f"SELECT * FROM '{paths.kalshi_markets}/*.parquet'").df()
    polymarket = con.execute(f"SELECT * FROM '{paths.polymarket_markets}/*.parquet'").df()
    return kalshi, polymarket


def _metric_rows(kalshi: pd.DataFrame, polymarket: pd.DataFrame) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = [
        {
            "metric": "market_count",
            "kalshi": int(len(kalshi)),
            "polymarket": int(len(polymarket)),
            "comparison_validity": "directional",
            "notes": "Counts use market-row definitions native to each dataset.",
        }
    ]
    if "volume" in kalshi.columns and "volume" in polymarket.columns:
        rows.append(
            {
                "metric": "total_native_volume",
                "kalshi": float(pd.to_numeric(kalshi["volume"], errors="coerce").sum()),
                "polymarket": float(pd.to_numeric(polymarket["volume"], errors="coerce").sum()),
                "comparison_validity": "limited",
                "notes": "Kalshi volume is contracts; Polymarket volume is generally USD. Do not compare as equal units.",
            }
        )
        rows.append(
            {
                "metric": "median_native_volume",
                "kalshi": float(pd.to_numeric(kalshi["volume"], errors="coerce").median()),
                "polymarket": float(pd.to_numeric(polymarket["volume"], errors="coerce").median()),
                "comparison_validity": "limited",
                "notes": "Distribution shape is useful; absolute units differ.",
            }
        )
    if "status" in kalshi.columns and "closed" in polymarket.columns:
        kalshi_finalized = int((kalshi["status"] == "finalized").sum())
        polymarket_closed = int(polymarket["closed"].fillna(False).astype(bool).sum())
        rows.append(
            {
                "metric": "closed_or_finalized_count",
                "kalshi": kalshi_finalized,
                "polymarket": polymarket_closed,
                "comparison_validity": "limited",
                "notes": "Kalshi finalized is closer to resolution; Polymarket closed may not prove resolved outcome encoding.",
            }
        )
    if "result" in kalshi.columns and "outcome_prices" in polymarket.columns:
        kalshi_resolved = int(kalshi["result"].isin(["yes", "no"]).sum())
        polymarket_price_resolved = int(
            (polymarket["outcome_prices"].map(encoded_resolution_status) == "resolved").sum()
        )
        rows.append(
            {
                "metric": "resolved_outcome_encoded_count",
                "kalshi": kalshi_resolved,
                "polymarket": polymarket_price_resolved,
                "comparison_validity": "directional",
                "notes": "Kalshi uses explicit yes/no result; Polymarket count is inferred from terminal-looking outcome_prices.",
            }
        )
    return rows


def compute_comparison(kalshi: pd.DataFrame, polymarket: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, object]]:
    """Compare only metrics supported by both datasets."""
    if kalshi.empty or polymarket.empty:
        raise ForecastLabDataError("Both Kalshi and Polymarket market tables must contain rows.")

    table = pd.DataFrame(_metric_rows(kalshi, polymarket))
    payload = {
        "project": "ExchangeLens",
        "metrics": dataframe_records(table, digits=2),
        "fairness_warnings": [
            "Liquidity, volume, and resolution fields are not semantically identical across exchanges.",
            "Do not infer forecast quality from raw market counts.",
            "Calibration comparisons require comparable resolved outcome mappings and probability snapshots.",
        ],
    }
    return table, payload


def run(data_root: str | Path = "data", sample: bool = False) -> dict[str, Path]:
    """Run ExchangeLens comparison and export compact artifacts."""
    paths = resolve_paths(data_root)
    table, payload = compute_comparison(*load_markets(data_root, sample))
    payload["sample_mode"] = sample
    return {
        "csv": write_csv(table, paths.outputs / "exchange_comparison_summary.csv"),
        "json": write_json(payload, paths.outputs / "exchange_comparison_summary.json"),
        "frontend_json": write_json(payload, paths.frontend_data / "exchange_comparison_summary.json"),
    }


def main() -> None:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description="Compute ExchangeLens comparison outputs.")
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
