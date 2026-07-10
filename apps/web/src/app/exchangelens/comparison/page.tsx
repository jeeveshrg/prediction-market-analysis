import type { Metadata } from "next";
import { DataStateBanner } from "@/components/DataStateBanner";
import { EmptyState } from "@/components/EmptyState";
import { ExchangeComparisonValidityTable } from "@/components/ExchangeComparisonValidityTable";
import { LimitationCard } from "@/components/LimitationCard";
import { MethodologyCallout } from "@/components/MethodologyCallout";
import { PageHeader } from "@/components/PageHeader";
import { SectionRule } from "@/components/SectionRule";
import { loadExchangeComparison } from "@/lib/data";
import { humanizeMetricName } from "@/lib/format";
import { exchangelensNav } from "@/lib/nav";

export const metadata: Metadata = { title: "Comparison" };

export default function ComparisonPage() {
  const comparison = loadExchangeComparison();
  const cmp = comparison.data;

  return (
    <div>
      <PageHeader
        kicker="ExchangeLens"
        title="Comparison"
        deck="Every shared metric, its per-exchange value, and an explicit verdict on whether comparing the two numbers is valid. The verdicts are part of the exported data, not interface copy."
        subNav={exchangelensNav("/exchangelens/comparison")}
      />

      <DataStateBanner loaded={comparison} label="Exchange comparison" />

      {!cmp ? (
        <EmptyState fileName={comparison.fileName} />
      ) : (
        <>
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

          <SectionRule title="Shared metrics with validity verdicts" />
          <ExchangeComparisonValidityTable metrics={cmp.metrics ?? []} />

          <SectionRule title="Unsupported comparisons" />
          {cmp.unsupported_metrics && cmp.unsupported_metrics.length > 0 ? (
            <div className="max-w-3xl space-y-6">
              {cmp.unsupported_metrics.map((u) => (
                <LimitationCard
                  key={u.metric}
                  severity="blocker"
                  title={humanizeMetricName(u.metric)}
                >
                  {u.reason ?? "No reason recorded."}{" "}
                  {u.status ? `Status: ${u.status}.` : ""}
                </LimitationCard>
              ))}
            </div>
          ) : (
            <p className="text-[13px] text-ink-2">
              No unsupported metrics are recorded in this export.
            </p>
          )}

          <SectionRule title="Method" />
          <MethodologyCallout href="/exchangelens/methodology">
            <p>
              A comparison is marked valid only when both exchanges encode the
              same meaning in the same units. Limited means the shape is shared
              but definitions or coverage differ; invalid means the units or
              semantics differ enough that a head-to-head reading would be a
              unit error. Unsupported metrics have no defensible basis yet and
              are excluded from display as results anywhere on this site.
            </p>
          </MethodologyCallout>
        </>
      )}
    </div>
  );
}
