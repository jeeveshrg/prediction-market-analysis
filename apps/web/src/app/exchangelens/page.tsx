import type { Metadata } from "next";
import Link from "next/link";
import { DataStateBanner } from "@/components/DataStateBanner";
import { EmptyState } from "@/components/EmptyState";
import { ExchangeComparisonValidityTable } from "@/components/ExchangeComparisonValidityTable";
import { MethodologyCallout } from "@/components/MethodologyCallout";
import { MetricCard, MetricRow } from "@/components/MetricCard";
import { PageHeader } from "@/components/PageHeader";
import { PolymarketProfilePanel } from "@/components/PolymarketProfilePanel";
import { SectionRule } from "@/components/SectionRule";
import { loadExchangeComparison, loadPolymarketProfile } from "@/lib/data";
import { formatNumber, humanizeMetricName } from "@/lib/format";
import { exchangelensNav } from "@/lib/nav";

export const metadata: Metadata = { title: "ExchangeLens" };

export default function ExchangeLensPage() {
  const comparison = loadExchangeComparison();
  const profile = loadPolymarketProfile();
  const cmp = comparison.data;

  const metrics = cmp?.metrics ?? [];
  const validCount = metrics.filter((m) => m.comparison_validity === "valid").length;
  const limitedCount = metrics.filter((m) => m.comparison_validity === "limited").length;
  const invalidCount = metrics.filter((m) => m.comparison_validity === "invalid").length;

  return (
    <div>
      <PageHeader
        kicker="Project 02"
        title="ExchangeLens"
        deck="How do Kalshi and Polymarket differ as data systems? ExchangeLens compares the two exchanges only where their data supports the same meaning, and names every comparison it refuses to make."
        subNav={exchangelensNav("/exchangelens")}
      />

      <DataStateBanner loaded={comparison} label="Exchange comparison" />

      {!cmp ? (
        <EmptyState fileName={comparison.fileName} />
      ) : (
        <>
          <SectionRule title="Comparison validity at a glance" />
          <MetricRow>
            <MetricCard
              label="Metrics evaluated"
              value={formatNumber(metrics.length)}
              note="Shared metrics with values from both exchanges."
            />
            <MetricCard
              label="Valid comparisons"
              value={formatNumber(validCount)}
              note="Same meaning and units on both exchanges."
            />
            <MetricCard
              label="Limited comparisons"
              value={formatNumber(limitedCount)}
              note="Shared shape, but definitions or coverage differ."
            />
            <MetricCard
              label="Invalid comparisons"
              value={formatNumber(invalidCount)}
              note="Shown for transparency, never as a result."
            />
          </MetricRow>

          <SectionRule title="Fairness warnings" />
          {cmp.fairness_warnings && cmp.fairness_warnings.length > 0 ? (
            <ul className="max-w-3xl list-none space-y-2 text-[14px] leading-relaxed text-ink-2">
              {cmp.fairness_warnings.map((w) => (
                <li key={w}>▲ {w}</li>
              ))}
            </ul>
          ) : (
            <p className="text-[13px] text-ink-2">
              No fairness warnings are recorded in this export.
            </p>
          )}

          <SectionRule title="Metric-by-metric validity" />
          <ExchangeComparisonValidityTable metrics={metrics} />
          <p className="mt-4 text-[13px]">
            <Link href="/exchangelens/comparison" className="text-signal hover:underline">
              Full comparison detail, including unsupported metrics
            </Link>
          </p>

          {cmp.unsupported_metrics && cmp.unsupported_metrics.length > 0 ? (
            <>
              <SectionRule title="Explicitly unsupported" />
              <div className="max-w-3xl space-y-3">
                {cmp.unsupported_metrics.map((u) => (
                  <p key={u.metric} className="text-[14px] leading-relaxed text-ink-2">
                    <span className="font-semibold text-alert">
                      ✕ {humanizeMetricName(u.metric)}.
                    </span>{" "}
                    {u.reason ?? "No reason recorded."}
                  </p>
                ))}
              </div>
            </>
          ) : null}
        </>
      )}

      <SectionRule title="Polymarket dataset profile" />
      <DataStateBanner loaded={profile} label="Polymarket profile" />
      {profile.data ? (
        <>
          <PolymarketProfilePanel profile={profile.data} />
          <p className="mt-4 text-[13px]">
            <Link href="/exchangelens/overview" className="text-signal hover:underline">
              Structural overview of both datasets
            </Link>
          </p>
        </>
      ) : (
        <EmptyState fileName={profile.fileName} />
      )}

      <SectionRule title="Method" />
      <MethodologyCallout href="/exchangelens/methodology">
        <p>
          Kalshi and Polymarket encode volume, liquidity, status, and
          resolution differently. Each shared metric carries a validity
          verdict, and cross-exchange calibration and volatility stay marked
          unavailable until comparable inputs are validated. Absence of a
          comparison here is a statement, not an omission.
        </p>
      </MethodologyCallout>
    </div>
  );
}
