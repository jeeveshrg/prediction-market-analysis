import type { ReactNode } from "react";

/** A section heading sitting on a hairline rule, broadsheet style. */
export function SectionRule({ title, aside }: { title: string; aside?: ReactNode }) {
  return (
    <div className="mb-5 mt-14 flex items-baseline justify-between border-t border-rule-strong pt-3">
      <h2 className="text-[17px] font-semibold tracking-tight text-ink">{title}</h2>
      {aside ? <div className="text-[12px] text-ink-3">{aside}</div> : null}
    </div>
  );
}
