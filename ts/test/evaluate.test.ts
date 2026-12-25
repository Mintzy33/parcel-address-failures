import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { naiveStringNormalizer } from "../src/adapters/naive-string-normalizer.js";
import { evaluateAdapter } from "../src/evaluate.js";
import { findRepoRoot } from "../src/paths.js";
import { formatScorecardTable } from "../src/scorecard.js";
import { validateRepository } from "../src/validate.js";
import type { AddressAdapter, AdapterInput, AdapterResult } from "../src/types.js";

class OracleAdapter implements AddressAdapter {
  readonly name = "oracle-fixture-reader";

  constructor(
    private readonly outcomes: Map<
      string,
      { outcome: AdapterResult["outcome"]; parcel_ids: string[] }
    >,
  ) {}

  resolve(input: AdapterInput): AdapterResult {
    const expected = this.outcomes.get(input.case_id);
    if (!expected) {
      throw new Error(`missing oracle row for ${input.case_id}`);
    }
    return {
      outcome: expected.outcome,
      parcel_ids: expected.parcel_ids,
      failure_mode_id: null,
      confidence: 1,
      normalized_address: input.address_strings[0] ?? null,
      notes: "oracle",
    };
  }
}

describe("evaluator", () => {
  it("runs the naive adapter and scores every failure mode", async () => {
    const report = validateRepository(findRepoRoot());
    assert.equal(report.ok, true);
    assert.ok(report.taxonomy);
    assert.ok(report.fixtures);

    const scorecard = await evaluateAdapter(
      naiveStringNormalizer,
      report.taxonomy,
      report.fixtures,
    );

    assert.equal(scorecard.adapter, "naive-string-normalizer");
    assert.equal(scorecard.case_count, report.fixtures.cases.length);
    assert.equal(scorecard.modes.length, 12);
    assert.equal(scorecard.passed, 0);
    assert.equal(scorecard.failed, scorecard.case_count);
    assert.ok(scorecard.cases.every((row) => row.actual_outcome === "street_geocode"));

    const table = formatScorecardTable(scorecard);
    assert.match(table, /FM-01/);
    assert.match(table, /TOTAL/);
    assert.match(table, /naive-string-normalizer/);
  });

  it("awards a perfect score to an adapter that returns the expected parcel outcome", async () => {
    const report = validateRepository(findRepoRoot());
    assert.ok(report.taxonomy);
    assert.ok(report.fixtures);

    const outcomes = new Map(
      report.fixtures.cases.map((item) => [
        item.id,
        {
          outcome: item.expected_outcome,
          parcel_ids: item.expected_parcel_ids,
        },
      ]),
    );
    const scorecard = await evaluateAdapter(
      new OracleAdapter(outcomes),
      report.taxonomy,
      report.fixtures,
    );
    assert.equal(scorecard.passed, scorecard.case_count);
    assert.equal(scorecard.pass_rate, 1);
  });
});
