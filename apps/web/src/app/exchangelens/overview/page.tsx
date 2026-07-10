import type { Metadata } from "next";
import { DataStateBanner } from "@/components/DataStateBanner";
import { EmptyState } from "@/components/EmptyState";
import { MethodologyCallout } from "@/components/MethodologyCallout";
import { PageHeader } from "@/components/PageHeader";
import { PolymarketProfilePanel } from "@/components/PolymarketProfilePanel";
import { SectionRule } from "@/components/SectionRule";
import { loadExchangeComparison, loadPolymarketProfile } from "@/lib/data";
import { exchangelensNav } from "@/lib/nav";

export const metadata: Metadata = { title: "Overview" };

const STRUCTURE_ROWS: Array<{ dimension: string; kalshi: string; polymarket: string }> = [
  {
    dimension: "Market definition",
    kalshi: "Event contract with an explicit rulebook question",
    polymarket: "Native market row; definitions vary by market family",
  },
  {
    dimension: "Price encoding",
    kalshi: "Cents (0–100), maps directly to implied percent",
    polymarket: "Outcome price array per market (0–1 per outcome)",
  },
  {
    dimension: "Resolution field",
    kalshi: "Explicit status=finalized with result=yes/no",
    polymarket: "None; resolution inferred from closed + terminal prices",
  },
  {
    dimension: "Volume denomination",
    kalshi: "Contracts",
    polymarket: "Generally USD",
  },
  {
    dimension: "Liquidity field",
    kalshi: "Not compared in this export",
    polymarket: "Native current-liquidity value",
  },
];

export default function OverviewPage() {
  const profile = loadPolymarketProfile();
  const comparison = loadExchangeComparison();

  return (
    <div>
      <PageHeader
        kicker="ExchangeLens"
        title="Structural overview"
        deck="Before any number is compared, the two exchanges have to be understood as different data systems. This page profiles what each dataset actually encodes."
        subNav={exchangelensNav("/exchangelens/overview")}
      />

      <DataStateBanner loaded={comparison} label="Exchange comparison" />

      <SectionRule title="How the two data models differ" />
      <div className="overflow-x-auto">
        <table className="w-full border-collapse text-[13px]">
          <thead>
            <tr className="border-b border-rule-strong text-left text-[12px] uppercase tracking-[0.05em] text-ink-3">
              <th className="py-2 pr-4 font-medium">Dimension</th>
              <th className="py-2 pr-4 font-medium">
                <span className="text-kalshi">Kalshi</span>
              </th>
              <th className="py-2 font-medium">
                <span className="text-polymarket">Polymarket</span>
              </th>
            </tr>
          </thead>
          <tbody>
            {STRUCTURE_ROWS.map((row) => (
              <tr key={row.dimension} className="border-b border-rule align-top">
                <td className="w-44 py-2.5 pr-4 font-medium text-ink">{row.dimension}</td>
                <td className="py-2.5 pr-4 leading-relaxed text-ink-2">{row.kalshi}</td>
                <td className="py-2.5 leading-relaxed text-ink-2">{row.polymarket}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="mt-2 max-w-3xl text-[12px] leading-relaxed text-ink-3">
        These structural differences are why several numeric comparisons are
        marked limited or invalid: the fields exist on both sides but do not
        mean the same thing.
      </p>

      <SectionRule title="Polymarket dataset profile" />
      <DataStateBanner loaded={profile} label="Polymarket profile" />
      {profile.data ? (
        <PolymarketProfilePanel profile={profile.data} />
      ) : (
        <EmptyState fileName={profile.fileName} />
      )}

      {profile.data?.warnings && profile.data.warnings.length > 0 ? (
        <>
          <SectionRule title="Warnings recorded in this export" />
          <ul className="max-w-2xl list-none space-y-2 text-[13px] leading-relaxed text-ink-2">
            {profile.data.warnings.map((w) => (
              <li key={w}>▲ {w}</li>
            ))}
          </ul>
        </>
      ) : null}

      <SectionRule title="Method" />
      <MethodologyCallout href="/exchangelens/methodology">
        <p>
          The Kalshi side of ExchangeLens draws on the ForecastLab pipeline
          (explicit resolved outcomes); the Polymarket side is a structural
          profile because the dataset lacks an authoritative result field.
          Inferred fields are labeled inferred wherever they appear.
        </p>
      </MethodologyCallout>
    </div>
  );
}
