# Product Experience: ForecastLab and ExchangeLens

## Blindspot Pass

- Generic SaaS risk: decorative cards, vague metrics, hero marketing copy, and unearned AI language.
- Gambling risk: odds-first screens, profit language, picks, leaderboards, neon crypto styling, or action verbs like bet, buy, and win.
- Misleading chart risk: mixing cents and dollars, hiding sample size, smoothing sparse markets, and comparing closed vs finalized as identical.
- Necessary pages: dashboards, tables, calibration, volatility, market detail, methodology, findings, comparison, liquidity, resolution behavior, fairness controls, and final report.
- Recruiter 10-second takeaway: this is a serious forecasting intelligence product with credible data boundaries.
- Technical reviewer 60-second takeaway: the product validates schema assumptions, exports compact summaries, and separates analysis from UI.
- Cut from V1: user accounts, live trading, personalized alerts, decorative animations, and any recommendation engine.

## ForecastLab Pages

1. Home dashboard: objective is to summarize calibration, volatility, and dataset freshness. Layout uses a dense header, four key stats, reliability curve, volatility movers, and recent findings. Show loading skeletons and empty dataset states. Do not show betting calls to action.
2. Market search/table: objective is filtering markets by title, status, category, volume, and outcome availability. Use sortable table, compact filters, and sample-size badges. Do not use card grids.
3. Calibration page: objective is forecast accuracy. Use reliability curve, decile table, Brier score, ECE, and sample warnings. Do not hide low-count buckets.
4. Volatility page: objective is market movement. Use top movers table, range chart, and price-path sparklines. Do not label volatility as opportunity.
5. Category reliability page: objective is compare calibration by domain. Use category table and small multiples only when categories are validated.
6. Individual market page: objective is inspect one market lifecycle. Use price path, trades summary, outcome, and methodological notes.
7. Methodology page: objective is trust. Show formulas, joins, exclusions, and dataset caveats.
8. Research findings page: objective is communicate evidence-backed observations. Use findings with charts, caveats, and reproducibility metadata.

## ExchangeLens Pages

1. Comparison overview: objective is high-level Kalshi vs Polymarket differences with fairness warnings.
2. Market coverage: objective is compare market counts and categories only where supported.
3. Liquidity comparison: objective is compare native liquidity fields with unit warnings.
4. Volatility comparison: objective is compare comparable price-movement definitions only after normalization.
5. Calibration comparison: objective is side-by-side reliability curves when outcome mapping exists for both.
6. Resolution behavior: objective is compare closed/finalized timing and ambiguity.
7. Fairness controls/methodology: objective is make invalid comparisons explicit.
8. Final report: objective is an exportable narrative with charts, tables, caveats, and next analyses.

## Visual System

White, black, and gray base; restrained blue accent for ForecastLab and muted red accent only for warnings or error bands. Typography-first, chart-first, compact research terminal density. No warm cream, gradient glow, crypto neon, noisy bento layouts, or generic default component styling.

## Component List

Metric strip, reliability chart, volatility table, market search table, market detail timeline, caveat callout, methodology formula block, export button, dataset freshness indicator, empty/loading/error states, and compact report sections.

## Data Visualization Rules

Always show units, sample size, bucket counts, filters, and caveats. Never compare incompatible units without a warning. Prefer simple line, scatter, bar, histogram, and table views. Avoid decorative motion and chart smoothing unless statistically justified.

## Homepage Wireframe

Header: ForecastLab, dataset timestamp, export actions.

Top strip: resolved markets, joined trades, Brier score, ECE.

Main: reliability curve left, volatility movers right.

Lower: market table preview and latest research findings.

Footer band: methodology caveats and dataset limitations.

## Recruiter-Facing Product Story

ForecastLab turns prediction-market data into a credible forecasting intelligence workspace. It shows whether market probabilities were calibrated, where markets moved sharply, and when comparisons across exchanges are valid or invalid.

## What Codex Should Build First

Build offline data pipelines and compact frontend JSON before building UI. The first UI should consume `forecastlab/frontend_data/*.json`, show calibration and volatility honestly, and include methodology caveats from day one.

