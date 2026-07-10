import type { PolymarketProfile, ProfileMetric } from "@/lib/data";
import { formatNumber, humanizeMetricName } from "@/lib/format";

const GROUPS: Array<{ title: string; match: (metric: string) => boolean }> = [
  {
    title: "Market counts and status",
    match: (m) =>
      ["market_count", "closed_count", "not_closed_count", "active_count"].includes(m),
  },
  {
    title: "Volume (native units, generally USD)",
    match: (m) => m.startsWith("volume_"),
  },
  {
    title: "Liquidity (native current-liquidity units)",
    match: (m) => m.startsWith("liquidity_"),
  },
  {
    title: "Outcomes and inferred resolution",
    match: (m) =>
      m.includes("outcome") || m.includes("resolved") || m.includes("unresolved"),
  },
];

function isInferred(metric: ProfileMetric): boolean {
  return (
    (metric.metric ?? "").includes("inferred") ||
    (metric.notes ?? "").toLowerCase().includes("inferred")
  );
}

/**
 * Structural profile of the Polymarket dataset. Groups only render when
 * their fields exist in the export; inferred fields are labeled as inferred.
 */
export function PolymarketProfilePanel({ profile }: { profile: PolymarketProfile }) {
  const metrics = profile.metrics ?? [];
  const used = new Set<ProfileMetric>();

  const groups = GROUPS.map((group) => {
    const items = metrics.filter((m) => m.metric && group.match(m.metric));
    items.forEach((m) => used.add(m));
    return { ...group, items };
  }).filter((group) => group.items.length > 0);

  const ungrouped = metrics.filter((m) => !used.has(m));
  if (ungrouped.length > 0) {
    groups.push({ title: "Other fields", match: () => false, items: ungrouped });
  }

  if (groups.length === 0) {
    return (
      <p className="border border-rule px-5 py-8 text-center text-[13px] text-ink-2">
        No profile metrics are present in this export.
      </p>
    );
  }

  return (
    <div className="space-y-8">
      {profile.columns_detected && profile.columns_detected.length > 0 ? (
        <p className="text-[13px] leading-relaxed text-ink-2">
          Columns detected in the Polymarket markets data:{" "}
          {profile.columns_detected.map((c, i) => (
            <span key={c}>
              <code className="font-mono text-[12px] text-ink">{c}</code>
              {i < (profile.columns_detected?.length ?? 0) - 1 ? ", " : ""}
            </span>
          ))}
        </p>
      ) : null}

      {groups.map((group) => (
        <div key={group.title}>
          <h3 className="mb-2 text-[13px] font-semibold text-ink">{group.title}</h3>
          <table className="w-full border-collapse text-[13px]">
            <tbody className="tabular-nums">
              {group.items.map((m) => (
                <tr key={m.metric ?? JSON.stringify(m)} className="border-b border-rule align-top">
                  <td className="w-56 py-2 pr-4 text-ink">
                    {humanizeMetricName(m.metric)}
                    {isInferred(m) ? (
                      <span className="ml-2 text-[11px] font-medium uppercase tracking-[0.05em] text-caution">
                        inferred
                      </span>
                    ) : null}
                  </td>
                  <td className="w-28 py-2 pr-4 text-right font-medium text-ink">
                    {formatNumber(m.value ?? null)}
                  </td>
                  <td className="py-2 text-[12.5px] leading-relaxed text-ink-2">
                    {m.notes ?? ""}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ))}
    </div>
  );
}
