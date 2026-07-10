import type { Metadata } from "next";
import { CalibrationReliabilityChart } from "@/components/CalibrationReliabilityChart";
import { DataStateBanner } from "@/components/DataStateBanner";
import { EmptyState } from "@/components/EmptyState";
import { MethodologyCallout } from "@/components/MethodologyCallout";
import { MetricCard, MetricRow } from "@/components/MetricCard";
import { PageHeader } from "@/components/PageHeader";
import { SectionRule } from "@/components/SectionRule";
import { loadCalibrationSummary } from "@/lib/data";
import { formatNumber, formatPercentPoints } from "@/lib/format";
import { forecastlabNav } from "@/lib/nav";

export const metadata: Metadata = { title: "Calibration" };

export default function CalibrationPage() {
  const calibration = loadCalibrationSummary();
  const cal = calibration.data;

  return (
    <div>
      <PageHeader
        kicker="ForecastLab"
        title="Calibration"
        deck="A calibrated forecasting system is one where events priced at 70% happen about 70% of the time. This page bins executed trade prices into probability buckets and compares each bucket's predicted probability to its observed outcome frequency."
        subNav={forecastlabNav("/forecastlab/calibration")}
      />

      <DataStateBanner loaded={calibration} label="Kalshi calibration" />

      {!cal ? (
        <EmptyState fileName={calibration.fileName} />
      ) : (
        <>
          <SectionRule title="Headline measures" />
          <MetricRow>
            <MetricCard
              label="Brier score"
              value={formatNumber(cal.brier_score, 4)}
              note="Mean squared error of probability forecasts. Lower is better; 0.25 matches an uninformed 50% forecast."
            />
            <MetricCard
              label="Expected calibration error"
              value={formatPercentPoints(cal.expected_calibration_error, 2)}
              note="Count-weighted mean absolute gap between predicted probability and observed frequency across bins."
            />
            <MetricCard
              label="Trade observations"
              value={formatNumber(cal.joined_trades)}
              note="Executed trades joined to a finalized outcome."
            />
            <MetricCard
              label="Resolved markets"
              value={formatNumber(cal.resolved_markets)}
              note={`Joined to trades: ${formatNumber(cal.joined_markets)}.`}
            />
          </MetricRow>

          <SectionRule title="Reliability curve" />
          <CalibrationReliabilityChart
            buckets={cal.buckets ?? []}
            observationUnit={cal.observation_unit}
          />

          <SectionRule title="Data hygiene" />
          <table className="w-full max-w-xl border-collapse text-[13px]">
            <tbody className="tabular-nums">
              <tr className="border-b border-rule">
                <td className="py-2 pr-4 text-ink-2">Duplicate trades removed</td>
                <td className="py-2 text-right font-medium text-ink">
                  {formatNumber(cal.duplicate_trades_removed)}
                </td>
              </tr>
              <tr className="border-b border-rule">
                <td className="py-2 pr-4 text-ink-2">
                  Markets excluded for conflicting resolution records
                </td>
                <td className="py-2 text-right font-medium text-ink">
                  {formatNumber(cal.excluded_conflicting_resolution_markets)}
                </td>
              </tr>
            </tbody>
          </table>

          {cal.warnings && cal.warnings.length > 0 ? (
            <>
              <SectionRule title="Warnings recorded in this export" />
              <ul className="max-w-2xl list-none space-y-2 text-[13px] leading-relaxed text-ink-2">
                {cal.warnings.map((w) => (
                  <li key={w}>▲ {w}</li>
                ))}
              </ul>
            </>
          ) : null}

          <SectionRule title="Method" />
          <MethodologyCallout href="/forecastlab/methodology">
            <p>
              The observation unit is{" "}
              <code className="font-mono text-[12px]">
                {cal.observation_unit ?? "unrecorded"}
              </code>
              : each executed trade contributes one probability observation at
              its executed yes-price. Trades are binned into 10-point
              probability buckets; each bucket reports its mean predicted
              probability, observed outcome frequency, and observation count.
            </p>
            <p>
              No smoothing is applied and no line is drawn between bins. Empty
              buckets are absent, not interpolated.
            </p>
          </MethodologyCallout>
        </>
      )}
    </div>
  );
}
