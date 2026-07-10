import type { Metadata } from "next";
import { LimitationCard } from "@/components/LimitationCard";
import { PageHeader } from "@/components/PageHeader";
import { forecastlabNav } from "@/lib/nav";

export const metadata: Metadata = { title: "Limitations" };

export default function LimitationsPage() {
  return (
    <div>
      <PageHeader
        kicker="ForecastLab"
        title="Limitations"
        deck="Every measurement choice that shapes how the results should be read. Stated once, plainly, with severity."
        subNav={forecastlabNav("/forecastlab/limitations")}
      />

      <div className="max-w-3xl space-y-8">
        <LimitationCard
          severity="blocker"
          title="Sample-mode data supports no empirical claims"
        >
          While exports carry sample_mode: true, every number is deterministic
          mock output. The interface, contracts, and pipeline are real; the
          values are not. No finding may be quoted from this state.
        </LimitationCard>

        <LimitationCard
          severity="warning"
          title="Calibration is execution-weighted"
        >
          Each trade is one observation, so heavily traded markets dominate the
          bins. Results describe traded prices, not the average market. A
          per-market or time-weighted view would require quote snapshots the
          documented dataset does not provide.
        </LimitationCard>

        <LimitationCard
          severity="warning"
          title="Volatility ignores uneven time gaps"
        >
          The dispersion of consecutive trade-price changes treats a
          minute-apart pair and a week-apart pair identically. Markets with
          bursty trading can look more or less volatile than a time-normalized
          measure would show.
        </LimitationCard>

        <LimitationCard
          severity="warning"
          title="No order-book depth"
        >
          Trade prices reveal where trades happened, not how much liquidity
          stood behind them. Thin markets can print prices that few
          participants could actually transact at.
        </LimitationCard>

        <LimitationCard
          severity="info"
          title="Calibration is conditional on the resolved-market join"
        >
          Only markets that resolved and joined cleanly to trades are counted.
          Markets that were delisted, voided, or failed the join are excluded,
          and the exclusion counts are shown on the calibration page.
        </LimitationCard>

        <LimitationCard severity="info" title="Kalshi only, for now">
          Calibration and volatility currently cover Kalshi. Polymarket
          appears in ExchangeLens as a structural profile; its outcome encoding
          does not yet support the same resolved-outcome join.
        </LimitationCard>
      </div>
    </div>
  );
}
