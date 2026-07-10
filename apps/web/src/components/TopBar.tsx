import Link from "next/link";

const NAV = [
  { href: "/forecastlab", label: "ForecastLab" },
  { href: "/exchangelens", label: "ExchangeLens" },
];

export function TopBar() {
  return (
    <header className="border-b border-rule">
      <div className="mx-auto flex max-w-6xl items-baseline justify-between px-6 py-4">
        <Link href="/" className="text-[15px] font-semibold tracking-tight text-ink">
          ForecastLab <span className="text-ink-3">/</span> ExchangeLens
        </Link>
        <nav className="flex items-baseline gap-6" aria-label="Primary">
          {NAV.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className="text-[13px] text-ink-2 hover:text-ink"
            >
              {item.label}
            </Link>
          ))}
        </nav>
      </div>
    </header>
  );
}
