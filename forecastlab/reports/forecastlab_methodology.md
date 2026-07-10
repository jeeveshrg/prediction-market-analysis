# ForecastLab Methodology

ForecastLab measures prediction-market behavior as forecasting data, not as trading advice.

## V1 Measures

- Calibration: join Kalshi executions to finalized yes/no markets on `ticker`, treat `yes_price / 100` as the implied yes probability, and exclude invalid prices and unresolved joins.
- Reliability: group execution observations into `[0,10), …, [90,100)` percentage buckets and report mean probability, actual yes rate, and count for every observed bucket.
- Brier score: `mean((p - y)^2)` across joined trade executions.
- Expected calibration error: `sum(n_b * abs(actual_b - predicted_b)) / sum(n_b)`, reported in percentage points.
- Volatility: per-market movement in observed execution `yes_price`, including net change, range, standard deviation of sequential price changes, and largest absolute sequential swing.

## Validation

The scripts validate required files and columns, parse prices/timestamps defensively, reject out-of-range prices, exclude conflicting finalized results, and remove repeated non-null `trade_id` values from real-data calibration. Real trade aggregation uses DuckDB so the full trade table does not need to be loaded into pandas.

## Limitations

Trade prices are not quote snapshots. Calibration is execution-weighted, so active markets contribute more observations than quiet markets and repeated observations from one market share the same eventual outcome. Volatility is not normalized for unequal time gaps. Thin markets may look stable because few executions are observed.
