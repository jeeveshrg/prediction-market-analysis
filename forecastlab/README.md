# ForecastLab and ExchangeLens

ForecastLab is a research-only analytics layer for prediction-market calibration, volatility, and reliability work. ExchangeLens is the companion comparative layer for Kalshi vs Polymarket dataset structure and market behavior.

This is not a trading bot, betting product, or trade recommendation system. The scripts export small CSV/JSON/PNG artifacts for reports and future frontend use.

## Run Sample Mode

Sample mode works without downloading the full dataset:

```bash
uv sync --group dev
uv run python forecastlab/analysis/kalshi_calibration.py --sample
uv run python forecastlab/analysis/kalshi_volatility.py --sample
uv run python forecastlab/analysis/polymarket_profile.py --sample
uv run python forecastlab/analysis/exchange_comparison.py --sample
```

Write the larger CSV/JSON/PNG artifacts somewhere else while keeping the stable frontend contracts in `forecastlab/frontend_data/`:

```bash
uv run python forecastlab/analysis/kalshi_calibration.py --sample --output-dir /tmp/forecastlab-outputs
```

## Run Against Real Data

After `make setup` extracts `data/`, run:

```bash
uv run python forecastlab/analysis/kalshi_calibration.py --data-root data
uv run python forecastlab/analysis/kalshi_volatility.py --data-root data
uv run python forecastlab/analysis/polymarket_profile.py --data-root data
uv run python forecastlab/analysis/exchange_comparison.py --data-root data
```

`--data-root` and `--output-dir` accept absolute paths or paths relative to the repository root. All four scripts support `--sample`, `--data-root`, and `--output-dir`.

## Outputs

Analysis artifacts are written to `forecastlab/outputs/`.

Frontend-ready JSON is written to `forecastlab/frontend_data/`:

- `calibration_summary.json`
- `volatility_summary.json`
- `exchange_comparison_summary.json`
- `dataset_profile.json`
- `polymarket_profile.json` (same Polymarket profile contract, named for the analysis)

Each sample command overwrites its corresponding files with deterministic mock-data output. The JSON contracts contain `sample_mode: true`; do not present those values as real-market findings.

`forecastlab/outputs/` contains the larger CSV/JSON/PNG artifacts. `forecastlab/frontend_data/` is the compact, checked-in contract intended for frontend work.

## Data Caveats

- Kalshi prices are cents; Polymarket prices and volumes may use different native units.
- Kalshi `status=finalized` with `result=yes/no` is not the same semantic field as Polymarket `closed=true`.
- Volatility currently uses observed trade prices rather than full order-book snapshots.
- Calibration should be read as conditional on the available resolved market join.
- Cross-exchange calibration and volatility are explicitly marked `unavailable` in the ExchangeLens JSON until compatible inputs and normalization are validated.

The analysis reads local files only. It needs no account credentials, wallet access, exchange keys, or broad API scopes. Any future API integration should be separately justified and limited to the minimum read-only permission needed at that time.
