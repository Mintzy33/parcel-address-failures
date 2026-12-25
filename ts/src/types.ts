export const FAILURE_MODE_IDS = [
  "FM-01",
  "FM-02",
  "FM-03",
  "FM-04",
  "FM-05",
  "FM-06",
  "FM-07",
  "FM-08",
  "FM-09",
  "FM-10",
  "FM-11",
  "FM-12",
] as const;

export type FailureModeId = (typeof FAILURE_MODE_IDS)[number];

export const EXPECTED_OUTCOMES = [
  "resolved_to_parcels",
  "unresolved_unaddressed",
  "rejected_mailing_address",
  "ambiguous_needs_parcel_key",
  "stale_address_superseded",
] as const;

export type ExpectedOutcome = (typeof EXPECTED_OUTCOMES)[number];

export const ADAPTER_OUTCOMES = [
  ...EXPECTED_OUTCOMES,
  "street_geocode",
  "unresolved",
] as const;

export type AdapterOutcome = (typeof ADAPTER_OUTCOMES)[number];

export type Severity = "critical" | "high" | "medium";

export interface FailureMode {
  id: FailureModeId;
  slug: string;
  title: string;
  severity: Severity;
  symptoms: string[];
  why_naive_geocoders_fail: string;
  parcel_first_resolution_rule: string;
}

export interface TaxonomyDocument {
  schema_version: string;
  title: string;
  modes: FailureMode[];
}

export interface CaseContext {
  zip?: string;
  postal_city?: string;
  situs_city?: string;
  known_apn?: string;
  mailing_address?: string;
  legal_description?: string;
  related_parcel_ids?: string[];
  superseded_address?: string;
  current_situs_address?: string;
}

export interface TestCase {
  id: string;
  failure_mode_id: FailureModeId;
  address_strings: string[];
  county: string;
  state: string;
  context?: CaseContext;
  expected_outcome: ExpectedOutcome;
  expected_parcel_ids: string[];
  resolution_notes: string;
}

export interface FixtureDocument {
  schema_version: string;
  title: string;
  synthetic_notice: string;
  cases: TestCase[];
}

export interface AdapterInput {
  case_id: string;
  address_strings: string[];
  county: string;
  state: string;
  context?: CaseContext;
}

export interface AdapterResult {
  outcome: AdapterOutcome;
  parcel_ids: string[];
  failure_mode_id: FailureModeId | null;
  confidence: number;
  normalized_address: string | null;
  notes: string;
}

export interface AddressAdapter {
  readonly name: string;
  resolve(input: AdapterInput): AdapterResult | Promise<AdapterResult>;
}

export interface CaseScore {
  case_id: string;
  failure_mode_id: FailureModeId;
  passed: boolean;
  expected_outcome: ExpectedOutcome;
  expected_parcel_ids: string[];
  actual_outcome: AdapterOutcome;
  actual_parcel_ids: string[];
  actual_failure_mode_id: FailureModeId | null;
  confidence: number;
  notes: string;
  reason: string | null;
}

export interface ModeScore {
  failure_mode_id: FailureModeId;
  slug: string;
  title: string;
  cases: number;
  passed: number;
  failed: number;
  pass_rate: number;
}

export interface Scorecard {
  adapter: string;
  schema_version: string;
  case_count: number;
  passed: number;
  failed: number;
  pass_rate: number;
  modes: ModeScore[];
  cases: CaseScore[];
}
