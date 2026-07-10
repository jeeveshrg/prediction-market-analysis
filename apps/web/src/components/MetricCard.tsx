import type { ReactNode } from "react";

/**
 * A single stat: label, figure, unit, and observation count when available.
 * Grouped inside a MetricRow, which separates cards with hairline rules
 * rather than boxes.
 */
export function MetricCard({
  label,
  value,
  unit,
  count,
  countLabel = "observations",
  note,
}: {
  label: string;
  value: string;
  unit?: string;
  count?: number;
  countLabel?: string;
  note?: string;
}) {
  return (
    <div className="min-w-0 px-5 py-4 first:pl-0 last:pr-0">
      <p className="text-[12px] font-medium uppercase tracking-[0.06em] text-ink-3">
        {label}
      </p>
      <p className="mt-1 text-[28px] font-semibold leading-none tracking-tight text-ink">
        {value}
        {unit ? (
          <span className="ml-1 text-[14px] font-normal text-ink-2">{unit}</span>
        ) : null}
      </p>
      {count !== undefined ? (
        <p className="mt-2 text-[12px] tabular-nums text-ink-3">
          n = {count.toLocaleString("en-US")} {countLabel}
        </p>
      ) : null}
      {note ? <p className="mt-1 text-[12px] leading-snug text-ink-3">{note}</p> : null}
    </div>
  );
}

export function MetricRow({ children }: { children: ReactNode }) {
  return (
    <div className="grid grid-cols-2 divide-rule border-y border-rule sm:grid-cols-4 sm:divide-x">
      {children}
    </div>
  );
}
