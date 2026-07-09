# ForecastLab Methodology

ForecastLab measures prediction-market behavior as forecasting data, not as trading advice.

## V1 Measures

- Calibration: join Kalshi trades to finalized yes/no markets, treat `yes_price` as implied probability, bin into 10-point buckets, and compare actual yes outcome rate to mean implied probability.
- Brier score: average squared error between implied probability and binary outcome.
- Expected calibration error: count-weighted absolute gap between actual outcome rate and mean implied probability across buckets.
- Volatility: per-market movement in observed trade `yes_price`, including net change, price range, standard deviation of changes, and largest single observed swing.

## Validation

The scripts validate required columns before computing outputs. Missing parquet files produce a clear error unless `--sample` is used.

## Limitations

Trade prices are not the same as full market quote snapshots. Thin markets may have stale or sparse observations. Calibration excludes unresolved markets and rows that cannot be joined to a finalized yes/no outcome.

