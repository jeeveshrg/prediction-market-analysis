# Codex Blindspot Pass

This implementation pass assumes the product experience is already defined and focuses on offline data work, compact exports, and honest comparison boundaries.

## Files and Schemas to Inspect First

- `docs/SCHEMAS.md` for Kalshi and Polymarket parquet column contracts.
- `src/analysis/kalshi/*` for existing Kalshi analysis patterns.
- `src/analysis/polymarket/*` for existing Polymarket parsing and resolution inference.
- `src/common/analysis.py` for current output conventions.
- `pyproject.toml` and `Makefile` for dependency and quality-check commands.

## Data Assumptions That May Be Wrong

- Kalshi `yes_price` may not be present in every price-like dataset if a future snapshot table is used instead of trades.
- Polymarket `closed=true` is not guaranteed to mean a clean binary outcome is encoded.
- Polymarket `outcome_prices` can be missing, malformed, multi-outcome, or non-terminal.
- Kalshi volume and Polymarket volume do not necessarily use the same units.
- Categories may be absent or named differently across exchanges.

## Joins That May Fail

- Kalshi trades to markets on `ticker` when ticker formats drift or markets are not finalized.
- Polymarket trades to markets when token IDs, condition IDs, or legacy FPMM addresses are not available in the same export.
- Cross-exchange joins by category or topic because naming is not standardized.

## Columns That May Be Missing or Inconsistent

- Kalshi: `result`, `status`, `yes_price`, `created_time`, `volume`, `open_interest`.
- Polymarket: `outcome_prices`, `volume`, `liquidity`, `closed`, `active`, `category`.
- Timestamp columns may mix strings, timezone-aware datetimes, and nulls.

## What to Validate Before Analysis

- Required parquet files exist before real-data mode runs.
- Required columns exist before calculations.
- Price values parse to numeric values and fall within expected probability ranges.
- Resolution states are explicit or documented as inferred.
- Comparisons state unit and semantic differences.

## Output Tables Needed Before Frontend

- `calibration_summary.json` for reliability curve, Brier score, ECE, and bucket counts.
- `volatility_summary.json` for top movers and sparse-market warnings.
- `dataset_profile.json` for Polymarket schema-aware profile metrics.
- `exchange_comparison_summary.json` for fair cross-exchange metrics and warnings.

## What Can Be Built Without Full Data

- CLI shape, validation, sample fixtures, output contracts, report templates, and frontend JSON consumers.
- Visual QA against representative sample summaries.
- Methodology and caveat copy.

## What Should Be Mocked for Early UI

- Calibration buckets with visible count differences.
- Volatility movers with sparse-market warnings.
- Cross-exchange comparison rows with validity labels.
- Empty/loading/error states for missing data and unsupported metrics.

