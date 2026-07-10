/**
 * Loaders for the frontend JSON contracts exported by the forecastlab
 * analysis scripts. Server-side only: reads local static files, never a
 * network. Every field is optional so the UI degrades gracefully when a
 * contract gains or loses fields.
 */
import { readFileSync } from "node:fs";
import path from "node:path";

export interface DataStateFields {
  sample_mode?: boolean;
  generated_at?: string;
  warnings?: string[];
}

export interface CalibrationBucket {
  bucket?: string;
  bucket_low?: number;
  count?: number;
  mean_probability?: number;
  actual_rate?: number;
}

export interface CalibrationSummary extends DataStateFields {
  market?: string;
  observation_unit?: string;
  brier_score?: number;
  expected_calibration_error?: number;
  resolved_markets?: number;
  joined_markets?: number;
  joined_trades?: number;
  duplicate_trades_removed?: number;
  excluded_conflicting_resolution_markets?: number;
  buckets?: CalibrationBucket[];
}

export interface VolatilityMover {
  ticker?: string;
  first_price?: number;
  last_price?: number;
  min_price?: number;
  max_price?: number;
  mean_price?: number;
  net_change?: number;
  price_range?: number;
  largest_abs_swing?: number;
  volatility?: number;
  observations?: number;
}

export interface VolatilitySummary extends DataStateFields {
  market?: string;
  price_unit?: string;
  markets_analyzed?: number;
  markets_with_fewer_than_two_observations?: number;
  trade_observations?: number;
  top_movers?: VolatilityMover[];
}

export type ComparisonValidity = "valid" | "limited" | "invalid" | string;

export interface ComparisonMetric {
  metric?: string;
  kalshi?: number | null;
  polymarket?: number | null;
  comparison_validity?: ComparisonValidity;
  notes?: string;
}

export interface UnsupportedMetric {
  metric?: string;
  reason?: string;
  status?: string;
}

export interface ExchangeComparisonSummary extends DataStateFields {
  project?: string;
  fairness_warnings?: string[];
  metrics?: ComparisonMetric[];
  unsupported_metrics?: UnsupportedMetric[];
}

export interface ProfileMetric {
  metric?: string;
  value?: number | null;
  notes?: string;
}

export interface PolymarketProfile extends DataStateFields {
  market?: string;
  columns_detected?: string[];
  metrics?: ProfileMetric[];
}

export type LoadSource = "pipeline" | "snapshot";

export interface Loaded<T> {
  data: T | null;
  source: LoadSource | null;
  fileName: string;
}

/**
 * Reads a contract file. Prefers the live pipeline output at
 * forecastlab/frontend_data (present when running inside the repo), then the
 * committed snapshot in apps/web/data (what Vercel builds see). Returns null
 * data when neither exists or the JSON is malformed.
 */
function load<T>(fileName: string): Loaded<T> {
  const candidates: Array<[LoadSource, string]> = [
    ["pipeline", path.join(process.cwd(), "..", "..", "forecastlab", "frontend_data", fileName)],
    ["snapshot", path.join(process.cwd(), "data", fileName)],
  ];
  for (const [source, filePath] of candidates) {
    try {
      const raw = readFileSync(filePath, "utf8");
      return { data: JSON.parse(raw) as T, source, fileName };
    } catch {
      continue;
    }
  }
  return { data: null, source: null, fileName };
}

export function loadCalibrationSummary(): Loaded<CalibrationSummary> {
  return load<CalibrationSummary>("calibration_summary.json");
}

export function loadVolatilitySummary(): Loaded<VolatilitySummary> {
  return load<VolatilitySummary>("volatility_summary.json");
}

export function loadExchangeComparison(): Loaded<ExchangeComparisonSummary> {
  return load<ExchangeComparisonSummary>("exchange_comparison_summary.json");
}

export function loadPolymarketProfile(): Loaded<PolymarketProfile> {
  return load<PolymarketProfile>("polymarket_profile.json");
}

export function loadDatasetProfile(): Loaded<PolymarketProfile> {
  return load<PolymarketProfile>("dataset_profile.json");
}

/** True when any loaded contract reports sample_mode. */
export function anySampleMode(items: Array<Loaded<DataStateFields>>): boolean {
  return items.some((item) => item.data?.sample_mode === true);
}
