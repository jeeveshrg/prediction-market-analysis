# ForecastLab and ExchangeLens

ForecastLab is a research-only analytics layer for prediction-market calibration, volatility, and reliability work. ExchangeLens is the companion comparative layer for Kalshi vs Polymarket dataset structure and market behavior.

This is not a trading bot, betting product, or trade recommendation system. The scripts export small CSV/JSON/PNG artifacts for reports and future frontend use.

## Run Sample Mode

Sample mode works without downloading the full dataset:

```bash
uv run python forecastlab/analysis/kalshi_calibration.py --sample
uv run python forecastlab/analysis/kalshi_volatility.py --sample
uv run python forecastlab/analysis/polymarket_profile.py --sample
uv run python forecastlab/analysis/exchange_comparison.py --sample
```

## Run Against Real Data

After `make setup` extracts `data/`, run:

```bash
uv run python forecastlab/analysis/kalshi_calibration.py --data-root data
uv run python forecastlab/analysis/kalshi_volatility.py --data-root data
uv run python forecastlab/analysis/polymarket_profile.py --data-root data
uv run python forecastlab/analysis/exchange_comparison.py --data-root data
```

## Outputs

Analysis artifacts are written to `forecastlab/outputs/`.

Frontend-ready JSON is written to `forecastlab/frontend_data/`:

- `calibration_summary.json`
- `volatility_summary.json`
- `exchange_comparison_summary.json`
- `dataset_profile.json`

## Data Caveats

- Kalshi prices are cents; Polymarket prices and volumes may use different native units.
- Kalshi `status=finalized` with `result=yes/no` is not the same semantic field as Polymarket `closed=true`.
- Volatility currently uses observed trade prices rather than full order-book snapshots.
- Calibration should be read as conditional on the available resolved market join.

