import type { CalibrationBucket } from "@/lib/data";
import { formatNumber, formatPercentPoints } from "@/lib/format";

const W = 560;
const H = 420;
const M = { top: 16, right: 20, bottom: 44, left: 52 };
const PLOT_W = W - M.left - M.right;
const PLOT_H = H - M.top - M.bottom;
const TICKS = [0, 25, 50, 75, 100];
const LOW_N_THRESHOLD = 30;

function x(pct: number): number {
  return M.left + (pct / 100) * PLOT_W;
}

function y(pct: number): number {
  return M.top + PLOT_H - (pct / 100) * PLOT_H;
}

function radius(count: number): number {
  return Math.min(13, Math.max(4.5, 3 + Math.sqrt(count) * 1.6));
}

/**
 * Reliability curve: predicted probability bin vs observed outcome frequency,
 * with the perfect-calibration diagonal as reference. Dots are sized by
 * observation count; bins under n=30 render hollow. Both axes are fixed at
 * 0-100: no truncation, no smoothing, no interpolated line between bins.
 * A table twin below the plot carries the exact values.
 */
export function CalibrationReliabilityChart({
  buckets,
  observationUnit,
}: {
  buckets: CalibrationBucket[];
  observationUnit?: string;
}) {
  const points = buckets.filter(
    (b) =>
      typeof b.mean_probability === "number" &&
      typeof b.actual_rate === "number" &&
      typeof b.count === "number",
  );

  if (points.length === 0) {
    return (
      <p className="border border-rule px-5 py-8 text-center text-[13px] text-ink-2">
        No calibration bins are present in this export.
      </p>
    );
  }

  const hasLowN = points.some((b) => (b.count ?? 0) < LOW_N_THRESHOLD);

  return (
    <figure>
      <svg
        viewBox={`0 0 ${W} ${H}`}
        role="img"
        aria-label="Reliability curve: predicted probability bin versus observed outcome frequency, with the perfect-calibration diagonal for reference. Exact values follow in the table below."
        className="w-full max-w-xl"
      >
        {/* grid */}
        {TICKS.map((t) => (
          <g key={t}>
            <line x1={x(t)} y1={y(0)} x2={x(t)} y2={y(100)} stroke="#e3e2de" strokeWidth="1" />
            <line x1={x(0)} y1={y(t)} x2={x(100)} y2={y(t)} stroke="#e3e2de" strokeWidth="1" />
            <text x={x(t)} y={y(0) + 18} textAnchor="middle" fontSize="11" fill="#8a8985">
              {t}
            </text>
            <text x={x(0) - 8} y={y(t) + 4} textAnchor="end" fontSize="11" fill="#8a8985">
              {t}
            </text>
          </g>
        ))}

        {/* perfect-calibration diagonal */}
        <line x1={x(0)} y1={y(0)} x2={x(100)} y2={y(100)} stroke="#8a8985" strokeWidth="1.25" />
        <text
          x={x(62)}
          y={y(62) - 8}
          fontSize="11"
          fill="#5c5b57"
          transform={`rotate(-38.5 ${x(62)} ${y(62) - 8})`}
        >
          perfect calibration
        </text>

        {/* bins */}
        {points.map((b) => {
          const cx = x(b.mean_probability as number);
          const cy = y(b.actual_rate as number);
          const n = b.count as number;
          const lowN = n < LOW_N_THRESHOLD;
          const r = radius(n);
          return (
            <g key={b.bucket ?? `${b.bucket_low}`}>
              <circle
                cx={cx}
                cy={cy}
                r={r}
                fill={lowN ? "#fcfcfb" : "#1f4fa3"}
                stroke="#1f4fa3"
                strokeWidth="1.75"
              >
                <title>
                  {`${b.bucket ?? "bin"}: mean predicted ${formatPercentPoints(b.mean_probability)}, outcome frequency ${formatPercentPoints(b.actual_rate)}, n = ${formatNumber(n)}`}
                </title>
              </circle>
              <text
                x={cx + r + 5}
                y={cy + 4}
                fontSize="10.5"
                fill="#5c5b57"
                className="tabular-nums"
              >
                n={formatNumber(n)}
              </text>
            </g>
          );
        })}

        {/* axis titles */}
        <text x={M.left + PLOT_W / 2} y={H - 6} textAnchor="middle" fontSize="12" fill="#5c5b57">
          Mean predicted probability (%)
        </text>
        <text
          x={14}
          y={M.top + PLOT_H / 2}
          textAnchor="middle"
          fontSize="12"
          fill="#5c5b57"
          transform={`rotate(-90 14 ${M.top + PLOT_H / 2})`}
        >
          Observed outcome frequency (%)
        </text>
      </svg>

      <figcaption className="mt-2 max-w-xl text-[12px] leading-relaxed text-ink-3">
        Dot size reflects observation count per bin
        {observationUnit ? ` (unit: ${observationUnit.replaceAll("_", " ")})` : ""}. Hollow
        dots mark bins with fewer than {LOW_N_THRESHOLD} observations; estimates in those
        bins are weak evidence.
        {hasLowN ? " All hollow bins here should be read as structure, not findings." : ""}
      </figcaption>

      <div className="mt-5 overflow-x-auto">
        <table className="w-full max-w-xl border-collapse text-[13px]">
          <caption className="sr-only">
            Calibration bins with exact predicted probability, outcome frequency, and counts
          </caption>
          <thead>
            <tr className="border-b border-rule-strong text-left text-[12px] uppercase tracking-[0.05em] text-ink-3">
              <th className="py-2 pr-4 font-medium">Bin</th>
              <th className="py-2 pr-4 text-right font-medium">Mean predicted</th>
              <th className="py-2 pr-4 text-right font-medium">Outcome frequency</th>
              <th className="py-2 text-right font-medium">n</th>
            </tr>
          </thead>
          <tbody className="tabular-nums">
            {points.map((b) => (
              <tr key={b.bucket ?? `${b.bucket_low}`} className="border-b border-rule">
                <td className="py-2 pr-4 text-ink">{b.bucket ?? "–"}</td>
                <td className="py-2 pr-4 text-right text-ink">
                  {formatPercentPoints(b.mean_probability)}
                </td>
                <td className="py-2 pr-4 text-right text-ink">
                  {formatPercentPoints(b.actual_rate)}
                </td>
                <td className="py-2 text-right text-ink">{formatNumber(b.count)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </figure>
  );
}
