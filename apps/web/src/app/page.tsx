import Link from "next/link";
import { SectionRule } from "@/components/SectionRule";
import {
  anySampleMode,
  loadCalibrationSummary,
  loadExchangeComparison,
  loadPolymarketProfile,
  loadVolatilitySummary,
} from "@/lib/data";
import { formatNumber } from "@/lib/format";

export default function HomePage() {
  const calibration = loadCalibrationSummary();
  const volatility = loadVolatilitySummary();
  const comparison = loadExchangeComparison();
  const profile = loadPolymarketProfile();
  const sample = anySampleMode([calibration, volatility, comparison, profile]);

  return (
    <div>
      {/* Hero */}
      <section className="max-w-3xl">
        <h1 className="text-[40px] font-semibold leading-[1.1] tracking-tight text-ink">
          A research interface for studying how prediction markets price
          uncertainty.
        </h1>
        <p className="mt-5 max-w-2xl text-[16px] leading-relaxed text-ink-2">
          ForecastLab measures whether market prices behave like calibrated
          probability forecasts. ExchangeLens compares how Kalshi and
          Polymarket structure their data, with explicit boundaries around
          which comparisons are valid. Everything here is forecasting-system
          analysis: no positions, no recommendations, no accounts.
        </p>
      </section>

      {/* Sample-data warning */}
      {sample ? (
        <div className="mt-8 max-w-3xl border-l-4 border-caution bg-caution-bg px-4 py-3">
          <p className="text-[13px] font-semibold text-caution">
            ▲ This build runs on sample data
          </p>
          <p className="mt-1 text-[13px] leading-relaxed text-ink-2">
            The current exports are deterministic mock output used to develop
            the pipeline and interface. Every number on this site should be
            read as structure, not as a market finding. Each page states its
            data provenance.
          </p>
        </div>
      ) : null}

      {/* Two projects */}
      <SectionRule title="Two projects" />
      <div className="grid gap-px border border-rule bg-rule sm:grid-cols-2">
        <Link href="/forecastlab" className="group bg-paper p-7 hover:bg-info-bg">
          <p className="text-[12px] font-medium uppercase tracking-[0.08em] text-signal">
            Project 01
          </p>
          <h2 className="mt-2 text-[22px] font-semibold tracking-tight text-ink">
            ForecastLab
          </h2>
          <p className="mt-2 text-[14px] leading-relaxed text-ink-2">
            Calibration, reliability, and volatility analysis of resolved
            Kalshi markets. When prices said 70%, how often did the outcome
            happen?
          </p>
          <p className="mt-4 text-[13px] font-medium text-signal group-hover:underline">
            Open ForecastLab →
          </p>
        </Link>
        <Link href="/exchangelens" className="group bg-paper p-7 hover:bg-info-bg">
          <p className="text-[12px] font-medium uppercase tracking-[0.08em] text-polymarket">
            Project 02
          </p>
          <h2 className="mt-2 text-[22px] font-semibold tracking-tight text-ink">
            ExchangeLens
          </h2>
          <p className="mt-2 text-[14px] leading-relaxed text-ink-2">
            Kalshi vs Polymarket dataset structure, with fairness controls:
            every metric carries a comparison-validity verdict, and invalid
            comparisons are named rather than charted.
          </p>
          <p className="mt-4 text-[13px] font-medium text-signal group-hover:underline">
            Open ExchangeLens →
          </p>
        </Link>
      </div>

      {/* Key outputs */}
      <SectionRule title="Available outputs" />
      <ul className="max-w-3xl space-y-3 text-[14px] leading-relaxed text-ink-2">
        <li>
          <span className="font-medium text-ink">Calibration summary.</span>{" "}
          Reliability bins, Brier score, and expected calibration error for
          resolved Kalshi markets
          {calibration.data?.joined_trades !== undefined
            ? ` (currently ${formatNumber(calibration.data.joined_trades)} joined trade observations)`
            : ""}
          .
        </li>
        <li>
          <span className="font-medium text-ink">Volatility summary.</span>{" "}
          Per-market price movement, largest swings, and top movers
          {volatility.data?.markets_analyzed !== undefined
            ? ` across ${formatNumber(volatility.data.markets_analyzed)} analyzed markets`
            : ""}
          .
        </li>
        <li>
          <span className="font-medium text-ink">Polymarket profile.</span>{" "}
          Structural profile of the Polymarket dataset: counts, status
          distribution, and outcome-field availability.
        </li>
        <li>
          <span className="font-medium text-ink">Exchange comparison.</span>{" "}
          Shared metrics with per-metric validity verdicts and a list of
          comparisons that are explicitly unsupported.
        </li>
      </ul>

      {/* Methodology-first positioning */}
      <SectionRule title="Methodology first" />
      <div className="max-w-3xl space-y-3 text-[14px] leading-relaxed text-ink-2">
        <p>
          Calibration here is execution-weighted: each observed trade is a
          probability observation, so active markets contribute more
          observations than quiet ones. That choice is documented, not hidden,
          and it shapes how every result should be read.
        </p>
        <p>
          Cross-exchange metrics are compared only where both datasets support
          the same meaning. Where they do not, the interface says so:
          cross-exchange calibration and volatility are currently marked
          unavailable rather than approximated.
        </p>
        <p className="text-[13px]">
          <Link href="/forecastlab/methodology" className="text-signal hover:underline">
            ForecastLab methodology
          </Link>
          {" · "}
          <Link href="/exchangelens/methodology" className="text-signal hover:underline">
            ExchangeLens methodology
          </Link>
        </p>
      </div>

      {/* Limitations preview */}
      <SectionRule title="Known limitations" />
      <ul className="max-w-3xl list-none space-y-2 text-[14px] leading-relaxed text-ink-2">
        <li>
          ▲ Volatility uses observed trade prices, not full quote-book
          snapshots.
        </li>
        <li>
          ▲ Polymarket resolution is inferred from closed status and
          terminal-looking outcome prices; the dataset has no authoritative
          result field.
        </li>
        <li>
          ✕ Cross-exchange calibration and volatility comparisons are not yet
          supported by the data and are not shown.
        </li>
      </ul>
      <p className="mt-3 text-[13px]">
        <Link href="/forecastlab/limitations" className="text-signal hover:underline">
          All ForecastLab limitations
        </Link>
        {" · "}
        <Link href="/exchangelens/limitations" className="text-signal hover:underline">
          All ExchangeLens limitations
        </Link>
      </p>

      {/* Source */}
      <SectionRule title="Source" />
      <p className="max-w-3xl text-[14px] leading-relaxed text-ink-2">
        The analysis pipeline (DuckDB, Polars, offline processing to small JSON
        exports) and this interface live in one repository:{" "}
        <a
          href="https://github.com/jeeveshrg/prediction-market-analysis"
          className="text-signal hover:underline"
        >
          jeeveshrg/prediction-market-analysis
        </a>
        . Written reports are in{" "}
        <code className="font-mono text-[12.5px]">forecastlab/reports/</code>.
      </p>
    </div>
  );
}
