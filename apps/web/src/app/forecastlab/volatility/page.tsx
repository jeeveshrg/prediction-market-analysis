import type { Metadata } from "next";
import { DataStateBanner } from "@/components/DataStateBanner";
import { EmptyState } from "@/components/EmptyState";
import { MethodologyCallout } from "@/components/MethodologyCallout";
import { MetricCard, MetricRow } from "@/components/MetricCard";
import { PageHeader } from "@/components/PageHeader";
import { SectionRule } from "@/components/SectionRule";
import { VolatilityMoversTable } from "@/components/VolatilityMoversTable";
import { loadVolatilitySummary } from "@/lib/data";
import { formatNumber } from "@/lib/format";
import { forecastlabNav } from "@/lib/nav";

export const metadata: Metadata = { title: "Volatility" };

export default function VolatilityPage() {
  const volatility = loadVolatilitySummary();
  const vol = volatility.data;

  return (
    <div>
      <PageHeader
        kicker="ForecastLab"
        title="Volatility"
        deck="How much do market beliefs move over a market's life? This page measures observed trade-price movement per market: net change, largest single swing, and the dispersion of consecutive price changes."
        subNav={forecastlabNav("/forecastlab/volatility")}
      />

      <DataStateBanner loaded={volatility} label="Kalshi volatility" />

      {!vol ? (
        <EmptyState fileName={volatility.fileName} />
      ) : (
        <>
          <SectionRule
            title="Coverage"
            aside={vol.market ? `Exchange: ${vol.market}` : undefined}
          />
          <MetricRow>
            <MetricCard
              label="Markets analyzed"
              value={formatNumber(vol.markets_analyzed)}
            />
            <MetricCard
              label="Trade observations"
              value={formatNumber(vol.trade_observations)}
            />
            <MetricCard
              label="Price unit"
              value={vol.price_unit ?? "–"}
              note="All movement values on this page use this native unit."
            />
            <MetricCard
              label="Excluded markets"
              value={formatNumber(vol.markets_with_fewer_than_two_observations)}
              note="Fewer than two observations; movement is undefined."
            />
          </MetricRow>

          <SectionRule title="Top movers" />
          <VolatilityMoversTable
            movers={vol.top_movers ?? []}
            priceUnit={vol.price_unit}
          />

          {vol.warnings && vol.warnings.length > 0 ? (
            <>
              <SectionRule title="Warnings recorded in this export" />
              <ul className="max-w-2xl list-none space-y-2 text-[13px] leading-relaxed text-ink-2">
                {vol.warnings.map((w) => (
                  <li key={w}>▲ {w}</li>
                ))}
              </ul>
            </>
          ) : null}

          <SectionRule title="Method" />
          <MethodologyCallout href="/forecastlab/methodology">
            <p>
              Movement is computed from observed trade prices ordered in time.
              Large movement means the market revised its forecast sharply; it
              carries no implication about strategy, and this interface draws
              none.
            </p>
          </MethodologyCallout>
        </>
      )}
    </div>
  );
}
