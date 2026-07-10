import type { DataStateFields, Loaded } from "@/lib/data";

/**
 * States the provenance of the data on the page: sample vs real, generation
 * time when recorded, and whether it came from the live pipeline output or
 * the committed snapshot. Never hidden while sample_mode is true.
 */
export function DataStateBanner({
  loaded,
  label,
}: {
  loaded: Loaded<DataStateFields>;
  label?: string;
}) {
  const { data, source, fileName } = loaded;

  if (!data) {
    return (
      <div className="mb-8 border-l-4 border-alert bg-alert-bg px-4 py-3">
        <p className="text-[13px] font-semibold text-alert">
          ✕ Data unavailable{label ? ` — ${label}` : ""}
        </p>
        <p className="mt-1 text-[13px] leading-relaxed text-ink-2">
          <code className="font-mono text-[12px]">{fileName}</code> could not be
          read. This page shows structure only; no values are displayed.
        </p>
      </div>
    );
  }

  const sample = data.sample_mode === true;
  const generated = data.generated_at
    ? `Generated ${data.generated_at}.`
    : "Generation time is not recorded in this export.";
  const provenance =
    source === "pipeline"
      ? "Read from the live analysis output (forecastlab/frontend_data)."
      : "Read from the committed snapshot (apps/web/data).";

  if (sample) {
    return (
      <div className="mb-8 border-l-4 border-caution bg-caution-bg px-4 py-3">
        <p className="text-[13px] font-semibold text-caution">
          ▲ Sample data{label ? ` — ${label}` : ""}
        </p>
        <p className="mt-1 text-[13px] leading-relaxed text-ink-2">
          These values come from deterministic mock output used to develop the
          pipeline and interface. They are not market findings and support no
          empirical claims. {generated} {provenance}
        </p>
      </div>
    );
  }

  return (
    <div className="mb-8 border-l-4 border-good bg-paper px-4 py-3">
      <p className="text-[13px] font-semibold text-good">
        ● Real dataset export{label ? ` — ${label}` : ""}
      </p>
      <p className="mt-1 text-[13px] leading-relaxed text-ink-2">
        {generated} {provenance}
      </p>
    </div>
  );
}
