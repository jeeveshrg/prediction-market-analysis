/**
 * Copies the frontend JSON contracts from forecastlab/frontend_data into
 * apps/web/data so the app is self-contained (needed for Vercel builds where
 * the deploy root is apps/web). Run after regenerating analysis outputs:
 *
 *   npm run sync-data
 */
import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = resolve(here, "../../../forecastlab/frontend_data");
const target = resolve(here, "../data");

const files = [
  "calibration_summary.json",
  "volatility_summary.json",
  "exchange_comparison_summary.json",
  "polymarket_profile.json",
  "dataset_profile.json",
];

if (!existsSync(source)) {
  console.error(`Source directory not found: ${source}`);
  console.error("Run the forecastlab analysis scripts first (see forecastlab/README.md).");
  process.exit(1);
}

mkdirSync(target, { recursive: true });

let copied = 0;
for (const file of files) {
  const from = join(source, file);
  if (!existsSync(from)) {
    console.warn(`skip (missing): ${file}`);
    continue;
  }
  copyFileSync(from, join(target, file));
  copied += 1;
  console.log(`synced: ${file}`);
}

console.log(`${copied}/${files.length} files synced to apps/web/data`);
