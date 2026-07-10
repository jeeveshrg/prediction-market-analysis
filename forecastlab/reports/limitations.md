# Limitations

- This project is analytics-only and must not recommend trades or bets.
- Market availability differs across Kalshi and Polymarket because of regulatory, product, and data-collection differences.
- Volume, liquidity, status, and resolution fields are not always comparable across exchanges.
- Sample mode is for UI and pipeline development only.
- Sample rows are deterministic synthetic fixtures and are never evidence about either exchange.
- Kalshi calibration is execution-weighted rather than market-weighted or time-weighted.
- No documented quote history exists, so displayed probability, spread, depth, and closing-quote calibration are unavailable.
- Polymarket resolution is only inferred from closed status and terminal-looking binary prices in V1.
- Polymarket trade normalization, CTF token joins, legacy FPMM joins, and collateral filtering are outside the V1 profile.
- Volatility uses sequential execution changes and is not normalized for elapsed time.
- Dataset completeness, collection gaps, and freshness cannot be quantified without the real archive and a collection manifest.
- Real-data findings should include generation dates, dataset version notes, and any filtering rules.
- Frontend data should remain compact; raw trade datasets should not be shipped to the browser.
- Future charts should offer a colorblind-friendly palette and always show units, counts, and sample/real-data state.
