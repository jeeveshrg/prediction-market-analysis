# ForecastLab / ExchangeLens web

Read-only research dashboard for the ForecastLab and ExchangeLens projects.
It renders the static JSON contracts exported by `forecastlab/analysis/` and
nothing else: no backend, no auth, no cookies, no analytics, no tracking, no
network calls at runtime.

## Data flow

```
forecastlab/analysis/*.py  →  forecastlab/frontend_data/*.json  →  apps/web
```

The app reads each contract from two locations, in order:

1. `../../forecastlab/frontend_data/` — the live pipeline output (used when
   running inside the repo).
2. `apps/web/data/` — a committed snapshot (what Vercel builds see).

After regenerating analysis outputs, refresh the snapshot:

```bash
npm run sync-data
```

Every contract carries `sample_mode`. While it is `true`, every page shows a
sample-data banner and no value on the site may be quoted as a market finding.

## Run locally

```bash
cd apps/web
npm install
npm run dev        # http://localhost:3000
```

## Checks and build

```bash
npm run typecheck  # tsc --noEmit
npm run build      # production build
npm run start      # serve the production build
```

## Deploy to Vercel

1. Import the GitHub repository in Vercel.
2. Set **Root Directory** to `apps/web` (framework preset: Next.js; the
   default build command `next build` and install command `npm install` are
   correct).
3. Deploy. No environment variables are required.

To ship fresh data, rerun the analysis scripts, run `npm run sync-data`,
commit the updated `apps/web/data/*.json`, and push.

## Structure

```
src/app/                     routes (App Router, server components only)
  /                          landing
  /forecastlab               overview · calibration · volatility · methodology · limitations
  /exchangelens              summary · overview · comparison · methodology · limitations
src/components/              DataStateBanner, MetricCard, CalibrationReliabilityChart,
                             VolatilityMoversTable, PolymarketProfilePanel,
                             ExchangeComparisonValidityTable, MethodologyCallout,
                             LimitationCard, shell components
src/lib/                     typed loaders, formatting, section nav
data/                        committed snapshot of the JSON contracts
scripts/sync-data.mjs        refreshes data/ from forecastlab/frontend_data
```

Charts are hand-rolled SVG (no chart dependency). The entity palette
(Kalshi `#1F4FA3`, Polymarket `#B0532A`) is validated for colorblind
separation and contrast; identity and severity are always encoded with text
and glyphs in addition to color.
