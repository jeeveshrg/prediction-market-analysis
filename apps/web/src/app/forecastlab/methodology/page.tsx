import type { Metadata } from "next";
import { PageHeader } from "@/components/PageHeader";
import { forecastlabNav } from "@/lib/nav";

export const metadata: Metadata = { title: "Methodology" };

export default function MethodologyPage() {
  return (
    <div>
      <PageHeader
        kicker="ForecastLab"
        title="Methodology"
        deck="How the calibration and volatility numbers are computed, in enough detail to reproduce or dispute them."
        subNav={forecastlabNav("/forecastlab/methodology")}
      />

      <article className="max-w-[68ch] space-y-8 text-[15px] leading-relaxed text-ink-2">
        <section>
          <h2 className="mb-2 text-[17px] font-semibold text-ink">
            1. Data source and pipeline
          </h2>
          <p>
            Analysis runs offline over local Kalshi and Polymarket dataset
            files using DuckDB and Polars. Scripts in{" "}
            <code className="font-mono text-[13px]">forecastlab/analysis/</code>{" "}
            export the small JSON contracts this site reads from{" "}
            <code className="font-mono text-[13px]">forecastlab/frontend_data/</code>.
            The frontend never queries a network, an exchange, or an API; it
            reads static files only.
          </p>
        </section>

        <section>
          <h2 className="mb-2 text-[17px] font-semibold text-ink">
            2. Execution-weighted calibration
          </h2>
          <p>
            The observation unit is the trade execution. Each recorded trade on
            a resolved market contributes one probability observation at its
            executed yes-price (Kalshi cents map directly to implied percent).
            This is a deliberate choice with a known consequence: active
            markets contribute more observations than quiet markets, so results
            describe the calibration of traded prices, not a per-market
            average. Quote snapshots would allow time-weighted calibration, but
            they are not available in the documented dataset.
          </p>
          <p className="mt-2">
            Trades are joined to markets with a finalized yes/no result. Trades
            without a finalized outcome are excluded, as are markets with
            conflicting resolution records. Exclusion counts are exported and
            shown on the calibration page.
          </p>
        </section>

        <section>
          <h2 className="mb-2 text-[17px] font-semibold text-ink">
            3. Binning and measures
          </h2>
          <p>
            Observations are grouped into 10-point probability buckets. Each
            bucket reports its observation count, mean predicted probability,
            and observed outcome frequency. The Brier score is the mean squared
            error of the probability forecasts against binary outcomes.
            Expected calibration error is the count-weighted mean absolute gap
            between each bucket&apos;s predicted probability and its observed
            frequency. No smoothing or interpolation is applied anywhere.
          </p>
        </section>

        <section>
          <h2 className="mb-2 text-[17px] font-semibold text-ink">
            4. Volatility
          </h2>
          <p>
            Per market, observed trade prices are ordered in time. Net change
            is last minus first price; the largest swing is the biggest
            absolute change between consecutive observations; volatility is the
            standard deviation of consecutive price changes. Values stay in the
            exchange&apos;s native price unit (cents for Kalshi). Time gaps
            between trades are uneven and the current measure does not
            normalize for them.
          </p>
        </section>

        <section>
          <h2 className="mb-2 text-[17px] font-semibold text-ink">
            5. Sample mode vs real data
          </h2>
          <p>
            Every analysis script runs in two modes. Sample mode generates
            deterministic mock data so the full pipeline and this interface can
            be exercised without the multi-gigabyte dataset; its exports carry{" "}
            <code className="font-mono text-[13px]">sample_mode: true</code>{" "}
            and this site displays a sample-data notice wherever they are used.
            Real mode reads the extracted dataset via{" "}
            <code className="font-mono text-[13px]">--data-root</code>. The
            JSON contract is identical in both modes, so swapping in real data
            changes numbers, not code.
          </p>
        </section>

        <section>
          <h2 className="mb-2 text-[17px] font-semibold text-ink">
            6. Reproduction
          </h2>
          <pre className="overflow-x-auto border border-rule bg-paper px-4 py-3 font-mono text-[12.5px] leading-relaxed text-ink">
            {`uv sync --group dev
uv run python forecastlab/analysis/kalshi_calibration.py --sample
uv run python forecastlab/analysis/kalshi_volatility.py --sample
# real data, after make setup:
uv run python forecastlab/analysis/kalshi_calibration.py --data-root data`}
          </pre>
        </section>
      </article>
    </div>
  );
}
