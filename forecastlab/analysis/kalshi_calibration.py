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
import pandas as pd

if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parents[2]))

from forecastlab.utils.data_paths import duckdb_parquet_source, parquet_files, resolve_paths
from forecastlab.utils.export import dataframe_records, write_csv, write_json
from forecastlab.utils.metrics import brier_score, calibration_table, expected_calibration_error
from forecastlab.utils.validation import (
    ForecastLabDataError,
    emit_warnings,
    require_column_names,
    require_columns,
    require_files,
)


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
    require_files(market_files, "Kalshi markets")
    require_files(trade_files, "Kalshi trades")

    con = duckdb.connect()
    markets = con.execute(f"SELECT * FROM {duckdb_parquet_source(market_files)}").df()
    trades = con.execute(f"SELECT * FROM {duckdb_parquet_source(trade_files)}").df()
    return markets, trades


def compute_calibration(markets: pd.DataFrame, trades: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, object]]:
    """Join resolved markets to trades and compute calibration metrics."""
    require_columns(markets, ["ticker", "status", "result"], "Kalshi markets")
    require_columns(trades, ["ticker", "yes_price"], "Kalshi trades")

    warnings = [
        "Uses trade executions as probability observations; quote snapshots are not available in the documented dataset.",
        "Calibration is execution-weighted, so active markets contribute more observations than quiet markets.",
        "Trades without a finalized yes/no outcome are excluded.",
    ]
    market_working = markets.copy()
    market_working["status"] = market_working["status"].astype("string").str.lower()
    market_working["result"] = market_working["result"].astype("string").str.lower()
    resolved_candidates = market_working[
        (market_working["status"] == "finalized") & market_working["result"].isin(["yes", "no"])
    ]
    resolution_counts = resolved_candidates.groupby("ticker")["result"].nunique()
    conflicting_tickers = set(resolution_counts[resolution_counts > 1].index)
    if conflicting_tickers:
        warnings.append(
            f"Excluded {len(conflicting_tickers)} ticker(s) with conflicting finalized outcomes across market rows."
        )
    resolved = resolved_candidates[~resolved_candidates["ticker"].isin(conflicting_tickers)].drop_duplicates(
        "ticker", keep="last"
    )

    trade_working = trades.copy()
    duplicate_trades_removed = 0
    if "trade_id" in trade_working.columns:
        duplicate_trades_removed = int(trade_working["trade_id"].duplicated().sum())
        trade_working = trade_working.drop_duplicates("trade_id", keep="last")
        if duplicate_trades_removed:
            warnings.append(f"Removed {duplicate_trades_removed} duplicate trade_id row(s).")

    joined = trade_working.merge(resolved[["ticker", "result"]], on="ticker", how="inner")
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
        "joined_markets": int(joined["ticker"].nunique()),
        "joined_trades": int(len(joined)),
        "observation_unit": "trade_execution",
        "duplicate_trades_removed": duplicate_trades_removed,
        "excluded_conflicting_resolution_markets": len(conflicting_tickers),
        "brier_score": round(brier_score(joined["probability"], joined["outcome"]), 4),
        "expected_calibration_error": round(expected_calibration_error(table), 2),
        "buckets": dataframe_records(table, digits=2),
        "warnings": warnings,
    }
    return table, summary


def compute_calibration_from_parquet(
    market_files: list[Path], trade_files: list[Path]
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Compute real-data calibration in DuckDB without loading all trades into memory."""
    require_files(market_files, "Kalshi markets")
    require_files(trade_files, "Kalshi trades")
    con = duckdb.connect()
    market_source = duckdb_parquet_source(market_files)
    trade_source = duckdb_parquet_source(trade_files)
    market_columns = set(con.execute(f"DESCRIBE SELECT * FROM {market_source}").df()["column_name"])
    trade_columns = set(con.execute(f"DESCRIBE SELECT * FROM {trade_source}").df()["column_name"])
    require_column_names(market_columns, ["ticker", "status", "result"], "Kalshi markets")
    require_column_names(trade_columns, ["ticker", "yes_price"], "Kalshi trades")

    trade_rows = "SELECT ticker, yes_price FROM " + trade_source
    duplicate_trades_removed = 0
    if "trade_id" in trade_columns:
        duplicate_trades_removed = int(
            con.execute(
                f"SELECT count(*) - count(DISTINCT trade_id) FROM {trade_source} WHERE trade_id IS NOT NULL"
            ).fetchone()[0]
        )
        trade_rows = (
            f"SELECT ticker, yes_price FROM {trade_source} WHERE trade_id IS NULL UNION ALL "
            "SELECT ticker, yes_price FROM "
            f"(SELECT ticker, yes_price, row_number() OVER (PARTITION BY trade_id ORDER BY trade_id) AS occurrence "
            f"FROM {trade_source} WHERE trade_id IS NOT NULL) WHERE occurrence = 1"
        )

    con.execute(
        f"""
        CREATE TEMP VIEW resolved_candidates AS
        SELECT ticker, lower(CAST(result AS VARCHAR)) AS result
        FROM {market_source}
        WHERE lower(CAST(status AS VARCHAR)) = 'finalized'
          AND lower(CAST(result AS VARCHAR)) IN ('yes', 'no')
        """
    )
    conflicting_markets = int(
        con.execute(
            "SELECT count(*) FROM (SELECT ticker FROM resolved_candidates GROUP BY ticker HAVING count(DISTINCT result) > 1)"
        ).fetchone()[0]
    )
    con.execute(
        """
        CREATE TEMP VIEW resolved_markets AS
        SELECT ticker, min(result) AS result
        FROM resolved_candidates
        GROUP BY ticker
        HAVING count(DISTINCT result) = 1
        """
    )
    con.execute(
        f"""
        CREATE TEMP VIEW calibration_observations AS
        SELECT
            try_cast(t.yes_price AS DOUBLE) AS probability,
            CASE WHEN m.result = 'yes' THEN 1 ELSE 0 END AS outcome,
            t.ticker
        FROM ({trade_rows}) t
        INNER JOIN resolved_markets m USING (ticker)
        WHERE try_cast(t.yes_price AS DOUBLE) BETWEEN 1 AND 99
        """
    )
    counts = con.execute(
        """
        SELECT
            (SELECT count(*) FROM resolved_markets) AS resolved_markets,
            count(DISTINCT ticker) AS joined_markets,
            count(*) AS joined_trades,
            avg(power(probability / 100.0 - outcome, 2)) AS brier_score
        FROM calibration_observations
        """
    ).fetchone()
    if not counts or counts[2] == 0:
        raise ForecastLabDataError("No valid Kalshi trades joined to finalized yes/no markets.")
    table = con.execute(
        """
        SELECT
            CAST(floor(probability / 10) * 10 AS INTEGER) AS bucket_low,
            count(*) AS count,
            avg(probability) AS mean_probability,
            100.0 * avg(outcome) AS actual_rate
        FROM calibration_observations
        GROUP BY bucket_low
        ORDER BY bucket_low
        """
    ).df()
    table["bucket"] = table["bucket_low"].map(lambda value: f"{int(value)}-{int(value) + 10}%")
    table = table[["bucket", "bucket_low", "count", "mean_probability", "actual_rate"]]
    warnings = [
        "Uses trade executions as probability observations; quote snapshots are not available in the documented dataset.",
        "Calibration is execution-weighted, so active markets contribute more observations than quiet markets.",
        "Trades without a finalized yes/no outcome are excluded.",
    ]
    if duplicate_trades_removed:
        warnings.append(f"Removed {duplicate_trades_removed} duplicate trade_id row(s).")
    if conflicting_markets:
        warnings.append(f"Excluded {conflicting_markets} ticker(s) with conflicting finalized outcomes.")
    summary = {
        "market": "kalshi",
        "sample_mode": False,
        "resolved_markets": int(counts[0]),
        "joined_markets": int(counts[1]),
        "joined_trades": int(counts[2]),
        "observation_unit": "trade_execution",
        "duplicate_trades_removed": duplicate_trades_removed,
        "excluded_conflicting_resolution_markets": conflicting_markets,
        "brier_score": round(float(counts[3]), 4),
        "expected_calibration_error": round(expected_calibration_error(table), 2),
        "buckets": dataframe_records(table, digits=2),
        "warnings": warnings,
    }
    return table, summary


def save_figure(table: pd.DataFrame, path: Path) -> Path | None:
    """Generate a reliability curve PNG when matplotlib is available."""
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return None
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


def run(
    data_root: str | Path = "data",
    sample: bool = False,
    output_dir: str | Path | None = None,
) -> dict[str, Path]:
    """Run Kalshi calibration and write CSV, JSON, frontend JSON, and PNG outputs."""
    paths = resolve_paths(data_root, output_dir)
    if sample:
        table, summary = compute_calibration(*sample_data())
    else:
        table, summary = compute_calibration_from_parquet(
            parquet_files(paths.kalshi_markets), parquet_files(paths.kalshi_trades)
        )
    summary["sample_mode"] = sample
    figure = save_figure(table, paths.outputs / "kalshi_reliability_curve.png")
    if figure is None:
        summary["warnings"].append("Reliability curve PNG was skipped because matplotlib is unavailable.")
    emit_warnings(summary["warnings"])
    outputs = {
        "csv": write_csv(table, paths.outputs / "kalshi_calibration.csv"),
        "json": write_json(summary, paths.outputs / "kalshi_calibration.json"),
        "frontend_json": write_json(summary, paths.frontend_data / "calibration_summary.json"),
    }
    if figure is not None:
        outputs["png"] = figure
    return outputs


def main() -> None:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description="Compute ForecastLab Kalshi calibration outputs.")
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
