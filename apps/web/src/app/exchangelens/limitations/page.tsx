import type { Metadata } from "next";
import { LimitationCard } from "@/components/LimitationCard";
import { PageHeader } from "@/components/PageHeader";
import { exchangelensNav } from "@/lib/nav";

export const metadata: Metadata = { title: "Limitations" };

export default function LimitationsPage() {
  return (
    <div>
      <PageHeader
        kicker="ExchangeLens"
        title="Limitations"
        deck="The boundaries of what this comparison can honestly claim."
        subNav={exchangelensNav("/exchangelens/limitations")}
      />

      <div className="max-w-3xl space-y-8">
        <LimitationCard
          severity="blocker"
          title="Cross-exchange calibration is not supported"
        >
          Comparable probability snapshots and resolved-outcome mappings do not
          exist for both exchanges. No forecast-reliability comparison between
          Kalshi and Polymarket appears anywhere on this site, and none should
          be inferred from the metrics that do.
        </LimitationCard>

        <LimitationCard
          severity="blocker"
          title="Cross-exchange volatility is not supported"
        >
          Price series, timestamp coverage, and normalization rules are not yet
          validated as comparable across exchanges.
        </LimitationCard>

        <LimitationCard
          severity="blocker"
          title="Sample-mode data supports no empirical claims"
        >
          While exports carry sample_mode: true, the values are deterministic
          mock output. Schema facts (units, field availability, validity
          reasons) are real; the numbers are not.
        </LimitationCard>

        <LimitationCard
          severity="warning"
          title="Volume units differ by exchange"
        >
          Kalshi volume counts contracts; Polymarket volume is generally USD.
          Both totals are displayed in native units and marked invalid for
          direct comparison.
        </LimitationCard>

        <LimitationCard
          severity="warning"
          title="Polymarket resolution is inferred"
        >
          The dataset has no authoritative result field. Resolved and
          unresolved counts come from closed status plus terminal-looking
          outcome prices, and are labeled inferred wherever shown.
        </LimitationCard>

        <LimitationCard
          severity="warning"
          title="Market counts are not coverage"
        >
          The exchanges define a market row differently and the datasets cover
          different collection windows. Raw counts say nothing about breadth,
          depth, or forecast quality.
        </LimitationCard>

        <LimitationCard
          severity="info"
          title="Liquidity is a point-in-time native value"
        >
          The Polymarket liquidity field reflects current liquidity in native
          units at collection time; there is no Kalshi counterpart in this
          export, so no liquidity comparison is made.
        </LimitationCard>
      </div>
    </div>
  );
}
