import { readFileSync } from "node:fs";
import { Ajv2020 } from "ajv/dist/2020.js";
import type { ErrorObject } from "ajv";
import { repoPaths } from "./paths.js";
import type { FixtureDocument, TaxonomyDocument } from "./types.js";
import { FAILURE_MODE_IDS } from "./types.js";

export interface ValidationIssue {
  path: string;
  message: string;
}

export interface ValidationReport {
  ok: boolean;
  issues: ValidationIssue[];
  taxonomy?: TaxonomyDocument;
  fixtures?: FixtureDocument;
}

function readJson(path: string): unknown {
  return JSON.parse(readFileSync(path, "utf8")) as unknown;
}

function formatAjvErrors(errors: ErrorObject[] | null | undefined): ValidationIssue[] {
  if (!errors) {
    return [];
  }
  return errors.map((error) => ({
    path: error.instancePath || "/",
    message: error.message ?? "schema validation failed",
  }));
}

function integrityIssues(
  taxonomy: TaxonomyDocument,
  fixtures: FixtureDocument,
): ValidationIssue[] {
  const issues: ValidationIssue[] = [];
  const modeIds = taxonomy.modes.map((mode) => mode.id);
  const uniqueModeIds = new Set(modeIds);
  if (uniqueModeIds.size !== modeIds.length) {
    issues.push({ path: "/modes", message: "failure mode ids must be unique" });
  }
  for (const expected of FAILURE_MODE_IDS) {
    if (!uniqueModeIds.has(expected)) {
      issues.push({
        path: "/modes",
        message: `missing failure mode ${expected}`,
      });
    }
  }

  const slugs = taxonomy.modes.map((mode) => mode.slug);
  if (new Set(slugs).size !== slugs.length) {
    issues.push({ path: "/modes", message: "failure mode slugs must be unique" });
  }

  const caseIds = fixtures.cases.map((item) => item.id);
  if (new Set(caseIds).size !== caseIds.length) {
    issues.push({ path: "/cases", message: "test case ids must be unique" });
  }

  const counts = new Map<string, number>();
  for (const item of fixtures.cases) {
    if (!uniqueModeIds.has(item.failure_mode_id)) {
      issues.push({
        path: `/cases/${item.id}`,
        message: `unknown failure_mode_id ${item.failure_mode_id}`,
      });
    }
    const prefix = item.id.slice(4, 8);
    const expectedPrefix = item.failure_mode_id.replace("-", "");
    if (prefix !== expectedPrefix) {
      issues.push({
        path: `/cases/${item.id}`,
        message: `case id prefix ${prefix} does not match ${item.failure_mode_id}`,
      });
    }
    counts.set(item.failure_mode_id, (counts.get(item.failure_mode_id) ?? 0) + 1);
  }

  for (const modeId of FAILURE_MODE_IDS) {
    const count = counts.get(modeId) ?? 0;
    if (count < 5) {
      issues.push({
        path: "/cases",
        message: `${modeId} has ${count} cases; at least 5 are required`,
      });
    }
  }

  return issues;
}

export function validateRepository(root?: string): ValidationReport {
  const paths = repoPaths(root);
  const ajv = new Ajv2020({ allErrors: true, strict: true });
  const validateTaxonomy = ajv.compile(readJson(paths.failureModeSchema) as object);
  const validateFixtures = ajv.compile(readJson(paths.testCaseSchema) as object);

  const taxonomyRaw = readJson(paths.taxonomy);
  const fixturesRaw = readJson(paths.fixtures);
  const issues: ValidationIssue[] = [];

  if (!validateTaxonomy(taxonomyRaw)) {
    issues.push(...formatAjvErrors(validateTaxonomy.errors));
  }
  if (!validateFixtures(fixturesRaw)) {
    issues.push(...formatAjvErrors(validateFixtures.errors));
  }

  if (issues.length > 0) {
    return { ok: false, issues };
  }

  const taxonomy = taxonomyRaw as TaxonomyDocument;
  const fixtures = fixturesRaw as FixtureDocument;
  issues.push(...integrityIssues(taxonomy, fixtures));

  if (issues.length > 0) {
    return { ok: false, issues, taxonomy, fixtures };
  }
  return { ok: true, issues: [], taxonomy, fixtures };
}
