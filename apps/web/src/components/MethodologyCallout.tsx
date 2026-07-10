import Link from "next/link";
import type { ReactNode } from "react";

/** A ruled aside for method notes. Text, not decoration. */
export function MethodologyCallout({
  title = "Method note",
  href,
  children,
}: {
  title?: string;
  href?: string;
  children: ReactNode;
}) {
  return (
    <aside className="border-l-2 border-rule-strong py-1 pl-4">
      <p className="text-[12px] font-medium uppercase tracking-[0.06em] text-ink-3">
        {title}
      </p>
      <div className="mt-1 max-w-2xl space-y-2 text-[13px] leading-relaxed text-ink-2">
        {children}
      </div>
      {href ? (
        <p className="mt-2 text-[13px]">
          <Link href={href} className="text-signal hover:underline">
            Full methodology
          </Link>
        </p>
      ) : null}
    </aside>
  );
}
