import type { Metadata } from "next";
import { PageHeader } from "@/components/PageHeader";
import { exchangelensNav } from "@/lib/nav";

export const metadata: Metadata = { title: "Methodology" };

export default function MethodologyPage() {
  return (
    <div>
      <PageHeader
        kicker="ExchangeLens"
        title="Methodology"
        deck="How the comparison is kept fair: the validity rubric, the unit problems, and the comparisons we refuse to make."
        subNav={exchangelensNav("/exchangelens/methodology")}
      />

      <article className="max-w-[68ch] space-y-8 text-[15px] leading-relaxed text-ink-2">
        <section>
          <h2 className="mb-2 text-[17px] font-semibold text-ink">
            1. The fairness problem
          </h2>
          <p>
            Kalshi and Polymarket are different data systems. Kalshi volume
            counts contracts; Polymarket volume is generally USD. Kalshi
            resolution is an explicit finalized yes/no result; Polymarket has
            no result field, so resolution can only be inferred from closed
            status and terminal-looking outcome prices. Comparing such fields
            as if they were equal would manufacture findings. ExchangeLens
            treats fairness as data, not as caveat copy: the exported JSON
            carries a validity verdict and reason for every shared metric, and
            the interface renders exactly what the export states.
          </p>
        </section>

        <section>
          <h2 className="mb-2 text-[17px] font-semibold text-ink">
            2. The validity rubric
          </h2>
          <p>
            <span className="font-medium text-ink">Valid</span>: both exchanges
            encode the same meaning in the same units; the numbers may be read
            side by side.{" "}
            <span className="font-medium text-ink">Limited</span>: the metric
            shape is shared, but definitions, coverage, or market-row semantics
            differ; direction may be suggestive, magnitude is not.{" "}
            <span className="font-medium text-ink">Invalid</span>: units or
            semantics differ enough that a head-to-head reading is a unit
            error. Invalid values remain visible in native units for
            transparency, and the interface never presents them as a result.
          </p>
        </section>

        <section>
          <h2 className="mb-2 text-[17px] font-semibold text-ink">
            3. Unsupported comparisons
          </h2>
          <p>
            Cross-exchange calibration requires comparable probability
            snapshots and resolved-outcome mappings on both sides.
            Cross-exchange volatility requires comparable price series,
            timestamp coverage, and normalization rules. Neither condition is
            currently met, so both are exported with status{" "}
            <code className="font-mono text-[13px]">unavailable</code> and
            appear on this site only as named absences. Publishing an
            approximation would be easier and wrong.
          </p>
        </section>

        <section>
          <h2 className="mb-2 text-[17px] font-semibold text-ink">
            4. The Polymarket profile
          </h2>
          <p>
            The Polymarket side is a structural profile: market counts, status
            distribution, native volume and liquidity distributions, and
            outcome-field availability. Fields derived by inference (resolved
            and unresolved counts) are labeled inferred at every appearance.
            The documented market schema has no category column, so category
            distribution is skipped rather than fabricated.
          </p>
        </section>

        <section>
          <h2 className="mb-2 text-[17px] font-semibold text-ink">
            5. Sample mode vs real data
          </h2>
          <p>
            The comparison export carries{" "}
            <code className="font-mono text-[13px]">sample_mode</code> exactly
            like the ForecastLab contracts. While it is true, values are
            deterministic mock output: the validity verdicts and warnings
            describe real schema facts, but the numbers support no empirical
            claims and this site labels them accordingly.
          </p>
        </section>

        <section>
          <h2 className="mb-2 text-[17px] font-semibold text-ink">
            6. Reproduction
          </h2>
          <pre className="overflow-x-auto border border-rule bg-paper px-4 py-3 font-mono text-[12.5px] leading-relaxed text-ink">
            {`uv run python forecastlab/analysis/polymarket_profile.py --sample
uv run python forecastlab/analysis/exchange_comparison.py --sample
# real data, after make setup:
uv run python forecastlab/analysis/exchange_comparison.py --data-root data`}
          </pre>
        </section>
      </article>
    </div>
  );
}
