# ExchangeLens Methodology

ExchangeLens compares Kalshi and Polymarket only where the available datasets support comparison.

## V1 Comparisons

- Market counts by native market-row definitions: available but limited.
- Native volume summaries: present side by side but invalid as a direct comparison because Kalshi uses contracts and Polymarket generally uses USD.
- Kalshi finalized vs Polymarket closed counts: invalid as an equivalence because the lifecycle semantics differ.
- Explicit Kalshi result vs terminal-looking Polymarket outcome-price counts: invalid as an equivalence because one is authoritative and one is inferred.

## Fairness Controls

- Do not compare Kalshi contract volume directly to Polymarket USD volume.
- Do not treat Polymarket `closed` as identical to Kalshi `finalized`.
- Do not compare calibration until both exchanges have comparable probability observations and resolved outcome mappings.
- Display unsupported metrics as unavailable rather than filling them with synthetic values.

Cross-exchange calibration and volatility are marked unavailable in V1. No cross-exchange category comparison is emitted because the documented Polymarket table has no category field or validated shared taxonomy.

The pipeline reads local parquet files only and needs no credentials. Future exchange access must be separately justified and use only the minimum read-only scope required for the requested dataset.
