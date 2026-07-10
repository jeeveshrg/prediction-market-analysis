# Codex Blindspot Pass

This pass is based on `docs/SCHEMAS.md`, the indexer dataclasses, storage code, existing analyses, tests, and dependency configuration. No full dataset is present in the repository checkout.

## 1. Design-spec assumptions that may be wrong

- There is no documented quote-snapshot table. Kalshi time series come from executions, so “market probability” means observed trade `yes_price`, not the displayed midpoint or closing quote.
- Polymarket has no authoritative result column in the documented market parquet. A terminal-looking price pair can support an inference, not a verified resolution claim.
- “Closed,” “finalized,” and “resolved” are different states. They must not be merged into a single status without qualification.
- Exchange volume units differ: Kalshi records contracts; Polymarket records a native volume value documented as USD.
- Category is absent from the documented Polymarket schema.

## 2. Kalshi columns actually available

Markets document `ticker`, `event_ticker`, `market_type`, titles/subtitles, `status`, bid/ask fields, `last_price`, `volume`, `volume_24h`, `open_interest`, `result`, lifecycle timestamps, and `_fetched_at`. Trades document `trade_id`, `ticker`, `count`, `yes_price`, `no_price`, `taker_side`, `created_time`, and `_fetched_at`.

The indexer converts current dollar-string API fields to integer cents and fixed-point count strings to integers. Older parquet chunks may still drift, so V1 validates names and parses numeric values defensively.

## 3. Polymarket columns actually available

Markets document `id`, `condition_id`, `question`, `slug`, JSON-encoded `outcomes`, `outcome_prices`, and `clob_token_ids`, plus `volume`, `liquidity`, `active`, `closed`, lifecycle timestamps, optional `market_maker_address`, and `_fetched_at`. CTF trades are blockchain fills with asset IDs and raw amounts; they do not directly contain a normalized probability or market ID. Legacy FPMM trades use a different schema.

## 4. Metrics valid for both exchanges

- Market-row count is available for both, but only as a limited coverage comparison because exchange market definitions differ.
- Native volume summaries can be reported side by side, but the values are explicitly invalid for direct comparison because units differ.
- Status and inferred outcome-encoding counts can be displayed side by side only as structurally different fields, not as equivalent performance metrics.

## 5. Metrics valid only for Kalshi in V1

- Trade-execution calibration joined directly by `ticker` to explicit finalized `yes`/`no` results.
- Brier score and ECE for those joined execution observations.
- Execution-price movement and price-change volatility from `yes_price` and `created_time`.

Existing upstream code shows that Polymarket calibration is possible only after building token-resolution mappings and handling CTF/FPMM structures. That broader methodology is deliberately outside this V1 comparison.

## 6. Joins that may fail

- Kalshi trades are excluded when their ticker is missing from market metadata, not finalized, unresolved, or has conflicting result rows.
- Duplicate `trade_id` rows can double-weight calibration unless removed.
- Polymarket CTF trades require outcome token IDs; legacy trades require FPMM addresses and collateral metadata. IDs may be absent, malformed, or span incompatible eras.
- Categories and topics have no validated cross-exchange taxonomy, so V1 performs no category join.

## 7. Outcome-resolution fields available

Kalshi provides explicit market `result` plus `status`; V1 accepts only finalized `yes`/`no`. Polymarket provides `closed` and `outcome_prices`; V1 calls a closed binary pair near `[1, 0]` or `[0, 1]` “inferred resolved” and retains an explicit warning that this is not authoritative.

## 8. What cannot be measured honestly yet

- Cross-exchange calibration or forecast-quality rankings.
- Cross-exchange volatility without equivalent price series and time normalization.
- Displayed-quote calibration, spreads, depth, or order-book liquidity from the documented data.
- Polymarket category distribution when `category` is absent.
- Causal explanations for price movement or participant skill.
- Dataset freshness or completeness without a downloaded dataset and collection manifest.

## 9. What runs without the full dataset

All four CLIs run with deterministic `--sample` fixtures. Metrics, validation, strict CSV/JSON export, reliability plotting, frontend contracts, warnings, and failure states can all be tested without the 36 GiB archive.

## 10. What is mocked or sample-generated

Sample Kalshi markets, outcomes, executions, and price paths are synthetic. Sample Polymarket market metadata, volume/liquidity, and terminal-looking outcome prices are synthetic. Sample outputs are labeled `sample_mode: true` and must not be presented as empirical findings.
