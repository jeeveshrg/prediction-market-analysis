# ExchangeLens Methodology

ExchangeLens compares Kalshi and Polymarket only where the available datasets support comparison.

## V1 Comparisons

- Market counts by native market-row definitions.
- Native volume summaries when both market tables include `volume`.
- Closed/finalized counts with explicit fairness warnings.

## Fairness Controls

- Do not compare Kalshi contract volume directly to Polymarket USD volume.
- Do not treat Polymarket `closed` as identical to Kalshi `finalized`.
- Do not compare calibration until both exchanges have comparable probability observations and resolved outcome mappings.
- Display unsupported metrics as unavailable rather than filling them with synthetic values.

