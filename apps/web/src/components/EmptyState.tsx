export function EmptyState({ fileName, hint }: { fileName: string; hint?: string }) {
  return (
    <div className="border border-rule px-6 py-10 text-center">
      <p className="text-[14px] font-medium text-ink">
        No data file found: <code className="font-mono text-[13px]">{fileName}</code>
      </p>
      <p className="mx-auto mt-2 max-w-md text-[13px] leading-relaxed text-ink-2">
        {hint ??
          "Run the forecastlab analysis scripts to generate it, then run `npm run sync-data` in apps/web. Sample mode works without the full dataset."}
      </p>
    </div>
  );
}
