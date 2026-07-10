import type { VolatilityMover } from "@/lib/data";
import { formatNumber, formatSigned } from "@/lib/format";

/**
 * Top market movers by price movement. Values are shown in the export's
 * native price unit; movement is framed as forecast revision, not
 * opportunity.
 */
export function VolatilityMoversTable({
  movers,
  priceUnit,
  limit,
}: {
  movers: VolatilityMover[];
  priceUnit?: string;
  limit?: number;
}) {
  const rows = limit ? movers.slice(0, limit) : movers;

  if (rows.length === 0) {
    return (
      <p className="border border-rule px-5 py-8 text-center text-[13px] text-ink-2">
        No movers are present in this export.
      </p>
    );
  }

  const unit = priceUnit ? ` (${priceUnit})` : "";

  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse text-[13px]">
        <caption className="sr-only">
          Markets with the largest observed price movement
        </caption>
        <thead>
          <tr className="border-b border-rule-strong text-left text-[12px] uppercase tracking-[0.05em] text-ink-3">
            <th className="py-2 pr-4 font-medium">Market</th>
            <th className="py-2 pr-4 text-right font-medium">First → last{unit}</th>
            <th className="py-2 pr-4 text-right font-medium">Net change</th>
            <th className="py-2 pr-4 text-right font-medium">Largest swing</th>
            <th className="py-2 pr-4 text-right font-medium">Volatility</th>
            <th className="py-2 text-right font-medium">n obs</th>
          </tr>
        </thead>
        <tbody className="tabular-nums">
          {rows.map((m) => (
            <tr key={m.ticker ?? JSON.stringify(m)} className="border-b border-rule">
              <td className="py-2.5 pr-4 font-mono text-[12px] text-ink">
                {m.ticker ?? "–"}
              </td>
              <td className="py-2.5 pr-4 text-right text-ink">
                {formatNumber(m.first_price)} → {formatNumber(m.last_price)}
              </td>
              <td className="py-2.5 pr-4 text-right text-ink">
                {formatSigned(m.net_change)}
              </td>
              <td className="py-2.5 pr-4 text-right text-ink">
                {formatNumber(m.largest_abs_swing, 1)}
              </td>
              <td className="py-2.5 pr-4 text-right text-ink">
                {formatNumber(m.volatility, 2)}
              </td>
              <td className="py-2.5 text-right text-ink">
                {m.observations !== undefined ? formatNumber(m.observations) : "–"}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="mt-2 text-[12px] leading-relaxed text-ink-3">
        Volatility is the standard deviation of consecutive observed trade-price
        changes{priceUnit ? `, in ${priceUnit}` : ""}. It is not normalized for
        uneven time gaps between trades.
      </p>
    </div>
  );
}
