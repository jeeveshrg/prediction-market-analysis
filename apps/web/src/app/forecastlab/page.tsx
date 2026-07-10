import type { Metadata } from "next";
import Link from "next/link";
import { CalibrationReliabilityChart } from "@/components/CalibrationReliabilityChart";
import { DataStateBanner } from "@/components/DataStateBanner";
import { EmptyState } from "@/components/EmptyState";
import { LimitationCard } from "@/components/LimitationCard";
import { MethodologyCallout } from "@/components/MethodologyCallout";
import { MetricCard, MetricRow } from "@/components/MetricCard";
import { PageHeader } from "@/components/PageHeader";
import { SectionRule } from "@/components/SectionRule";
import { VolatilityMoversTable } from "@/components/VolatilityMoversTable";
import { loadCalibrationSummary, loadVolatilitySummary } from "@/lib/data";
import { formatNumber, formatPercentPoints } from "@/lib/format";
import { forecastlabNav } from "@/lib/nav";

export const metadata: Metadata = { title: "ForecastLab" };

export default function ForecastLabPage() {
  const calibration = loadCalibrationSummary();
  const volatility = loadVolatilitySummary();
  const cal = calibration.data;

  return (
    <div>
      <PageHeader
        kicker="Project 01"
        title="ForecastLab"
        deck="Do prediction-market prices behave like calibrated probability forecasts? ForecastLab joins resolved Kalshi markets to their trade history and measures the gap between what prices predicted and what happened."
        subNav={forecastlabNav("/forecastlab")}
      />

      <DataStateBanner loaded={calibration} label="Kalshi calibration" />

      {cal ? (
        <>
          <SectionRule
            title="Calibration summary"
            aside={cal.market ? `Exchange: ${cal.market}` : undefined}
          />
          <MetricRow>
            <MetricCard
              label="Brier score"
              value={formatNumber(cal.brier_score, 4)}
              note="Lower is better; 0.25 matches an uninformed 50% forecast."
              count={cal.joined_trades}
              countLabel="trade observations"
            />
            <MetricCard
              label="Expected calibration error"
              value={formatPercentPoints(cal.expected_calibration_error, 2)}
              note="Count-weighted mean gap between predicted and observed."
            />
            <MetricCard
              label="Resolved markets"
              value={formatNumber(cal.resolved_markets)}
              note="Markets with a finalized yes/no outcome."
            />
            <MetricCard
              label="Joined markets"
              value={formatNumber(cal.joined_markets)}
              note="Resolved markets successfully joined to trades."
            />
          </MetricRow>

          <SectionRule title="Reliability curve" />
          <CalibrationReliabilityChart
            buckets={cal.buckets ?? []}
            observationUnit={cal.observation_unit}
          />
          <p className="mt-4 text-[13px]">
            <Link href="/forecastlab/calibration" className="text-signal hover:underline">
              Full calibration detail
            </Link>
          </p>
        </>
      ) : (
        <EmptyState fileName={calibration.fileName} />
      )}

      <SectionRule title="Volatility preview" />
      {volatility.data ? (
        <>
          <VolatilityMoversTable
            movers={volatility.data.top_movers ?? []}
            priceUnit={volatility.data.price_unit}
            limit={3}
          />
          <p className="mt-4 text-[13px]">
            <Link href="/forecastlab/volatility" className="text-signal hover:underline">
              All movers and volatility detail
            </Link>
          </p>
        </>
      ) : (
        <EmptyState fileName={volatility.fileName} />
      )}

      <SectionRule title="Method" />
      <MethodologyCallout href="/forecastlab/methodology">
        <p>
          Calibration is execution-weighted: each recorded trade contributes
          one probability observation at its executed price. Active markets
          therefore carry more weight than quiet ones, and results describe
          traded prices rather than a per-market average.
        </p>
      </MethodologyCallout>

      <SectionRule title="Read this first" />
      <LimitationCard severity="warning" title="Sparse bins are structure, not findings">
        In sample mode every bin has one or two observations. The interface
        renders them hollow and the numbers exist to prove the pipeline works,
        not to describe any market.{" "}
        <Link href="/forecastlab/limitations" className="text-signal hover:underline">
          All limitations
        </Link>
        .
      </LimitationCard>
    </div>
  );
}
