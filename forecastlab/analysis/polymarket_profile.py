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

from forecastlab.utils.data_paths import duckdb_parquet_source, parquet_files, resolve_paths
from forecastlab.utils.export import dataframe_records, write_csv, write_json
from forecastlab.utils.metrics import encoded_resolution_status, parse_json_array
from forecastlab.utils.validation import (
    ForecastLabDataError,
    boolean_series,
    emit_warnings,
    optional_columns,
    require_files,
)


def sample_markets() -> pd.DataFrame:
    """Return mock Polymarket market metadata."""
    return pd.DataFrame(
        [
            {
                "id": "pm1",
                "question": "Will policy pass?",
                "outcomes": '["Yes", "No"]',
                "outcome_prices": '["1", "0"]',
                "volume": 120000.0,
                "liquidity": 18000.0,
                "active": False,
                "closed": True,
            },
            {
                "id": "pm2",
                "question": "Will inflation fall?",
                "outcomes": '["Yes", "No"]',
                "outcome_prices": '["0.42", "0.58"]',
                "volume": 82000.0,
                "liquidity": 9000.0,
                "active": True,
                "closed": False,
            },
            {
                "id": "pm3",
                "question": "Will team win?",
                "outcomes": '["Team", "Opponent"]',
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
    require_files(market_files, "Polymarket markets")
    return duckdb.connect().execute(f"SELECT * FROM {duckdb_parquet_source(market_files)}").df()


def _distribution_rows(name: str, values: pd.Series, unit: str) -> list[dict[str, object]]:
    """Return compact distribution rows for a numeric market field."""
    numeric = pd.to_numeric(values, errors="coerce").dropna()
    if numeric.empty:
        return []
    quantiles = numeric.quantile([0.0, 0.25, 0.5, 0.75, 1.0])
    labels = {0.0: "min", 0.25: "p25", 0.5: "median", 0.75: "p75", 1.0: "max"}
    rows = [
        {"metric": f"{name}_{labels[quantile]}", "value": float(value), "notes": f"Native {unit}."}
        for quantile, value in quantiles.items()
    ]
    rows.insert(
        0,
        {"metric": f"{name}_available_count", "value": int(numeric.size), "notes": "Non-null numeric rows."},
    )
    return rows


def compute_profile(markets: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, object]]:
    """Compute dataset profile summary using columns that exist."""
    if markets.empty:
        raise ForecastLabDataError("Polymarket markets table is empty.")

    present = optional_columns(
        markets,
        [
            "id",
            "volume",
            "liquidity",
            "active",
            "closed",
            "category",
            "outcomes",
            "outcome_prices",
            "end_date",
            "created_at",
        ],
    )
    profile_rows = [{"metric": "market_count", "value": int(len(markets)), "notes": "Rows in Polymarket markets data."}]
    warnings = ["Polymarket market rows use the exchange's native market definition."]

    if "closed" in markets.columns:
        closed = boolean_series(markets["closed"])
        closed_count = int(closed.eq(True).sum())
        profile_rows.append(
            {"metric": "closed_count", "value": closed_count, "notes": "Closed markets, not necessarily resolved."}
        )
        profile_rows.append(
            {
                "metric": "not_closed_count",
                "value": int(closed.eq(False).sum()),
                "notes": "Rows explicitly marked not closed; null/invalid status is excluded.",
            }
        )
    else:
        warnings.append("Resolved/unresolved status was not counted because `closed` is absent.")
    if "active" in markets.columns:
        active = boolean_series(markets["active"])
        profile_rows.append(
            {"metric": "active_count", "value": int(active.eq(True).sum()), "notes": "Rows marked active."}
        )
    if "volume" in markets.columns:
        volume = pd.to_numeric(markets["volume"], errors="coerce")
        profile_rows.append(
            {"metric": "volume_total", "value": float(volume.sum()), "notes": "Native volume field, generally USD."}
        )
        profile_rows.extend(_distribution_rows("volume", volume, "Polymarket volume units (generally USD)"))
    else:
        warnings.append("Volume distribution was skipped because `volume` is absent.")
    if "liquidity" in markets.columns:
        profile_rows.extend(_distribution_rows("liquidity", markets["liquidity"], "current liquidity units"))
    else:
        warnings.append("Liquidity distribution was skipped because `liquidity` is absent.")
    if "outcomes" in markets.columns:
        parsed_outcomes = markets["outcomes"].map(parse_json_array)
        profile_rows.extend(
            [
                {
                    "metric": "outcomes_available_count",
                    "value": int(parsed_outcomes.notna().sum()),
                    "notes": "Rows with a parseable outcomes array.",
                },
                {
                    "metric": "binary_outcomes_count",
                    "value": int(parsed_outcomes.map(lambda value: isinstance(value, list) and len(value) == 2).sum()),
                    "notes": "Rows with exactly two encoded outcomes.",
                },
            ]
        )
    else:
        warnings.append("Outcome availability was skipped because `outcomes` is absent.")
    if "outcome_prices" in markets.columns:
        resolution_status = markets["outcome_prices"].map(encoded_resolution_status)
        if "closed" in markets.columns:
            closed_mask = boolean_series(markets["closed"]).eq(True)
            profile_rows.append(
                {
                    "metric": "inferred_resolved_count",
                    "value": int(((resolution_status == "resolved") & closed_mask).sum()),
                    "notes": "Closed rows with terminal-looking binary prices; inferred, not authoritative resolution.",
                }
            )
        else:
            profile_rows.append(
                {
                    "metric": "terminal_price_encoded_count",
                    "value": int((resolution_status == "resolved").sum()),
                    "notes": "Terminal-looking binary prices without a closed field; not labeled resolved.",
                }
            )
        profile_rows.append(
            {
                "metric": "inferred_unresolved_count",
                "value": int((resolution_status == "unresolved").sum()),
                "notes": "Rows with parseable binary prices that do not look terminal.",
            }
        )
        profile_rows.append(
            {
                "metric": "invalid_outcome_price_count",
                "value": int((resolution_status == "invalid").sum()),
                "notes": "Rows where outcome_prices cannot be parsed as a binary price array.",
            }
        )
        if "closed" in markets.columns:
            warnings.append(
                "Resolution is inferred from `closed` and terminal-looking `outcome_prices`; no result field exists."
            )
        else:
            warnings.append("Terminal price encoding is reported, but resolution cannot be inferred without `closed`.")
    else:
        warnings.append("Resolution inference was skipped because `outcome_prices` is absent.")
    if "category" in markets.columns:
        category_counts = markets["category"].fillna("unknown").value_counts().head(20)
        for category, count in category_counts.items():
            profile_rows.append(
                {"metric": f"category:{category}", "value": int(count), "notes": "Top category distribution."}
            )
    else:
        warnings.append(
            "Category distribution was skipped because the documented market schema has no `category` column."
        )

    table = pd.DataFrame(profile_rows)
    payload = {
        "market": "polymarket",
        "columns_detected": present,
        "metrics": dataframe_records(table, digits=2),
        "warnings": warnings,
    }
    return table, payload


def run(
    data_root: str | Path = "data",
    sample: bool = False,
    output_dir: str | Path | None = None,
) -> dict[str, Path]:
    """Run Polymarket profile export."""
    paths = resolve_paths(data_root, output_dir)
    table, payload = compute_profile(load_markets(data_root, sample))
    payload["sample_mode"] = sample
    emit_warnings(payload["warnings"])
    return {
        "csv": write_csv(table, paths.outputs / "polymarket_profile.csv"),
        "json": write_json(payload, paths.outputs / "polymarket_profile.json"),
        "frontend_json": write_json(payload, paths.frontend_data / "polymarket_profile.json"),
        "dataset_profile_json": write_json(payload, paths.frontend_data / "dataset_profile.json"),
    }


def main() -> None:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description="Compute ForecastLab Polymarket profile outputs.")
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
