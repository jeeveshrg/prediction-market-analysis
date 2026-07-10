export function Footer() {
  return (
    <footer className="mt-20 border-t border-rule">
      <div className="mx-auto max-w-6xl space-y-2 px-6 py-8 text-[12px] leading-relaxed text-ink-3">
        <p>
          ForecastLab and ExchangeLens are research interfaces for studying how
          prediction markets price uncertainty. They do not offer trading
          advice, do not recommend positions, and do not evaluate any exchange
          as an investment venue.
        </p>
        <p>
          This site reads local static JSON exports only. No accounts, no
          wallets, no API keys, no cookies, no analytics, no tracking.
        </p>
        <p>
          <a
            className="text-signal hover:underline"
            href="https://github.com/jeeveshrg/prediction-market-analysis"
          >
            Source and analysis pipeline on GitHub
          </a>
        </p>
      </div>
    </footer>
  );
}
