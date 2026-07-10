import type { ComparisonMetric } from "@/lib/data";
import { formatNumber, humanizeMetricName } from "@/lib/format";

const VALIDITY: Record<string, { glyph: string; label: string; className: string }> = {
  valid: { glyph: "●", label: "Valid", className: "text-good" },
  limited: { glyph: "◐", label: "Limited", className: "text-caution" },
  invalid: { glyph: "✕", label: "Invalid", className: "text-alert" },
};

function validityBadge(validity?: string) {
  const v = VALIDITY[validity ?? ""] ?? {
    glyph: "○",
    label: validity ?? "Unstated",
    className: "text-ink-3",
  };
  return (
    <span className={`whitespace-nowrap text-[12px] font-semibold ${v.className}`}>
      {v.glyph} {v.label}
    </span>
  );
}

/**
 * The fairness core of ExchangeLens: each shared metric with per-exchange
 * values, an explicit comparison-validity verdict, and the reason. Invalid
 * comparisons keep their values visible but are never presented as a
 * head-to-head result.
 */
export function ExchangeComparisonValidityTable({ metrics }: { metrics: ComparisonMetric[] }) {
  if (metrics.length === 0) {
    return (
      <p className="border border-rule px-5 py-8 text-center text-[13px] text-ink-2">
        No comparison metrics are present in this export.
      </p>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse text-[13px]">
        <caption className="sr-only">
          Cross-exchange metrics with comparison validity and reasons
        </caption>
        <thead>
          <tr className="border-b border-rule-strong text-left text-[12px] uppercase tracking-[0.05em] text-ink-3">
            <th className="py-2 pr-4 font-medium">Metric</th>
            <th className="py-2 pr-4 text-right font-medium">
              <span className="text-kalshi">Kalshi</span>
            </th>
            <th className="py-2 pr-4 text-right font-medium">
              <span className="text-polymarket">Polymarket</span>
            </th>
            <th className="py-2 pr-4 font-medium">Direct comparison</th>
            <th className="py-2 font-medium">Why</th>
          </tr>
        </thead>
        <tbody>
          {metrics.map((m) => (
            <tr key={m.metric ?? JSON.stringify(m)} className="border-b border-rule align-top">
              <td className="py-2.5 pr-4 text-ink">{humanizeMetricName(m.metric)}</td>
              <td className="py-2.5 pr-4 text-right tabular-nums text-ink">
                {formatNumber(m.kalshi ?? null)}
              </td>
              <td className="py-2.5 pr-4 text-right tabular-nums text-ink">
                {formatNumber(m.polymarket ?? null)}
              </td>
              <td className="py-2.5 pr-4">{validityBadge(m.comparison_validity)}</td>
              <td className="py-2.5 max-w-sm text-[12.5px] leading-relaxed text-ink-2">
                {m.notes ?? "No reason recorded."}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="mt-2 text-[12px] leading-relaxed text-ink-3">
        Values marked Invalid are shown in each exchange&apos;s native units for
        transparency; reading them as a head-to-head result would be a unit
        error, not a finding.
      </p>
    </div>
  );
}
