import type { ReactNode } from "react";

export type LimitationSeverity = "info" | "warning" | "blocker";

const SEVERITY_STYLES: Record<
  LimitationSeverity,
  { label: string; glyph: string; border: string; text: string }
> = {
  info: { label: "Info", glyph: "●", border: "border-signal", text: "text-signal" },
  warning: { label: "Warning", glyph: "▲", border: "border-caution", text: "text-caution" },
  blocker: { label: "Blocker", glyph: "✕", border: "border-alert", text: "text-alert" },
};

/**
 * One limitation, stated plainly. Severity is triple-encoded: color, glyph,
 * and text label, so it survives grayscale and colorblind viewing.
 */
export function LimitationCard({
  severity,
  title,
  children,
}: {
  severity: LimitationSeverity;
  title: string;
  children: ReactNode;
}) {
  const s = SEVERITY_STYLES[severity];
  return (
    <div className={`border-l-4 ${s.border} py-1 pl-4`}>
      <p className={`text-[12px] font-semibold uppercase tracking-[0.06em] ${s.text}`}>
        {s.glyph} {s.label}
      </p>
      <p className="mt-1 text-[14px] font-medium text-ink">{title}</p>
      <div className="mt-1 max-w-2xl text-[13px] leading-relaxed text-ink-2">{children}</div>
    </div>
  );
}
