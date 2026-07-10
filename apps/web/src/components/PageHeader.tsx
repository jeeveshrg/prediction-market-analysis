import Link from "next/link";
import type { ReactNode } from "react";

interface SubNavItem {
  href: string;
  label: string;
  current?: boolean;
}

export function PageHeader({
  kicker,
  title,
  deck,
  subNav,
}: {
  kicker?: string;
  title: string;
  deck?: ReactNode;
  subNav?: SubNavItem[];
}) {
  return (
    <div className="mb-10">
      {kicker ? (
        <p className="mb-2 text-[12px] font-medium uppercase tracking-[0.08em] text-ink-3">
          {kicker}
        </p>
      ) : null}
      <h1 className="text-[32px] font-semibold leading-tight tracking-tight text-ink">
        {title}
      </h1>
      {deck ? (
        <p className="mt-3 max-w-2xl text-[15px] leading-relaxed text-ink-2">{deck}</p>
      ) : null}
      {subNav && subNav.length > 0 ? (
        <nav aria-label="Section" className="mt-6 flex flex-wrap gap-x-5 gap-y-1">
          {subNav.map((item) =>
            item.current ? (
              <span
                key={item.href}
                aria-current="page"
                className="border-b-2 border-signal pb-1 text-[13px] font-medium text-ink"
              >
                {item.label}
              </span>
            ) : (
              <Link
                key={item.href}
                href={item.href}
                className="pb-1 text-[13px] text-ink-2 hover:text-ink"
              >
                {item.label}
              </Link>
            ),
          )}
        </nav>
      ) : null}
      <hr className="mt-6 border-rule" />
    </div>
  );
}
