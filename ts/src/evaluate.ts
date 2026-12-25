import type {
  AddressAdapter,
  AdapterInput,
  AdapterResult,
  CaseScore,
  FailureModeId,
  FixtureDocument,
  ModeScore,
  Scorecard,
  TaxonomyDocument,
  TestCase,
} from "./types.js";
import { ADAPTER_OUTCOMES, FAILURE_MODE_IDS } from "./types.js";

function sortedIds(ids: string[]): string[] {
  return [...ids].sort();
}

function sameIds(left: string[], right: string[]): boolean {
  const a = sortedIds(left);
  const b = sortedIds(right);
  return a.length === b.length && a.every((value, index) => value === b[index]);
}

function isAdapterResult(value: unknown): value is AdapterResult {
  if (typeof value !== "object" || value === null) {
    return false;
  }
  const result = value as Partial<AdapterResult>;
  return (
    typeof result.outcome === "string" &&
    (ADAPTER_OUTCOMES as readonly string[]).includes(result.outcome) &&
    Array.isArray(result.parcel_ids) &&
    result.parcel_ids.every((id) => typeof id === "string") &&
    (result.failure_mode_id === null ||
      (typeof result.failure_mode_id === "string" &&
        (FAILURE_MODE_IDS as readonly string[]).includes(result.failure_mode_id))) &&
    typeof result.confidence === "number" &&
    (result.normalized_address === null ||
      typeof result.normalized_address === "string") &&
    typeof result.notes === "string"
  );
}

function toAdapterInput(testCase: TestCase): AdapterInput {
  const input: AdapterInput = {
    case_id: testCase.id,
    address_strings: testCase.address_strings,
    county: testCase.county,
    state: testCase.state,
  };
  if (testCase.context) {
    input.context = testCase.context;
  }
  return input;
}

function scoreCase(testCase: TestCase, result: AdapterResult): CaseScore {
  const outcomeMatch = result.outcome === testCase.expected_outcome;
  const parcelMatch = sameIds(result.parcel_ids, testCase.expected_parcel_ids);
  const passed = outcomeMatch && parcelMatch;
  let reason: string | null = null;
  if (!outcomeMatch && !parcelMatch) {
    reason = `outcome ${result.outcome} != ${testCase.expected_outcome}; parcel ids differ`;
  } else if (!outcomeMatch) {
    reason = `outcome ${result.outcome} != ${testCase.expected_outcome}`;
  } else if (!parcelMatch) {
    reason = "parcel ids differ from the expected set";
  }

  return {
    case_id: testCase.id,
    failure_mode_id: testCase.failure_mode_id,
    passed,
    expected_outcome: testCase.expected_outcome,
    expected_parcel_ids: testCase.expected_parcel_ids,
    actual_outcome: result.outcome,
    actual_parcel_ids: result.parcel_ids,
    actual_failure_mode_id: result.failure_mode_id,
    confidence: result.confidence,
    notes: result.notes,
    reason,
  };
}

function modeScores(
  taxonomy: TaxonomyDocument,
  caseScores: CaseScore[],
): ModeScore[] {
  return taxonomy.modes.map((mode) => {
    const rows = caseScores.filter((row) => row.failure_mode_id === mode.id);
    const passed = rows.filter((row) => row.passed).length;
    const cases = rows.length;
    return {
      failure_mode_id: mode.id,
      slug: mode.slug,
      title: mode.title,
      cases,
      passed,
      failed: cases - passed,
      pass_rate: cases === 0 ? 0 : passed / cases,
    };
  });
}

export async function evaluateAdapter(
  adapter: AddressAdapter,
  taxonomy: TaxonomyDocument,
  fixtures: FixtureDocument,
): Promise<Scorecard> {
  const caseScores: CaseScore[] = [];

  for (const testCase of fixtures.cases) {
    const raw = await adapter.resolve(toAdapterInput(testCase));
    if (!isAdapterResult(raw)) {
      throw new Error(
        `Adapter ${adapter.name} returned an invalid result for ${testCase.id}`,
      );
    }
    caseScores.push(scoreCase(testCase, raw));
  }

  const passed = caseScores.filter((row) => row.passed).length;
  const caseCount = caseScores.length;
  return {
    adapter: adapter.name,
    schema_version: fixtures.schema_version,
    case_count: caseCount,
    passed,
    failed: caseCount - passed,
    pass_rate: caseCount === 0 ? 0 : passed / caseCount,
    modes: modeScores(taxonomy, caseScores),
    cases: caseScores,
  };
}

export function classificationHits(scorecard: Scorecard): number {
  return scorecard.cases.filter(
    (row) => row.actual_failure_mode_id === row.failure_mode_id,
  ).length;
}

export type { FailureModeId };
