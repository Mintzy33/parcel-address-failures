import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { findRepoRoot } from "../src/paths.js";
import { validateRepository } from "../src/validate.js";

describe("schema validation", () => {
  it("accepts the canonical taxonomy and synthetic fixtures", () => {
    const report = validateRepository(findRepoRoot());
    assert.equal(report.ok, true, JSON.stringify(report.issues, null, 2));
    assert.equal(report.taxonomy?.modes.length, 12);
    assert.ok((report.fixtures?.cases.length ?? 0) >= 60);
  });

  it("covers every failure mode with at least five cases", () => {
    const report = validateRepository(findRepoRoot());
    assert.equal(report.ok, true);
    const counts = new Map<string, number>();
    for (const item of report.fixtures?.cases ?? []) {
      counts.set(item.failure_mode_id, (counts.get(item.failure_mode_id) ?? 0) + 1);
    }
    for (const mode of report.taxonomy?.modes ?? []) {
      assert.ok((counts.get(mode.id) ?? 0) >= 5, mode.id);
    }
  });
});
