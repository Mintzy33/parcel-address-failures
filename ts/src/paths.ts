import { existsSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const MARKER = join("taxonomy", "failure-modes.json");

export function findRepoRoot(startDir: string = process.cwd()): string {
  const envRoot = process.env.PARCEL_ADDRESS_FAILURES_ROOT;
  if (envRoot) {
    const resolved = resolve(envRoot);
    if (existsSync(join(resolved, MARKER))) {
      return resolved;
    }
    throw new Error(
      `PARCEL_ADDRESS_FAILURES_ROOT does not contain ${MARKER}: ${resolved}`,
    );
  }

  const candidates = [resolve(startDir)];
  const here = dirname(fileURLToPath(import.meta.url));
  candidates.push(here);

  for (const start of candidates) {
    let current = start;
    for (let i = 0; i < 8; i += 1) {
      if (existsSync(join(current, MARKER))) {
        return current;
      }
      const parent = dirname(current);
      if (parent === current) {
        break;
      }
      current = parent;
    }
  }

  throw new Error(
    "Could not find the parcel-address-failures repository root. Run from the repo or set PARCEL_ADDRESS_FAILURES_ROOT.",
  );
}

export function repoPaths(root: string = findRepoRoot()) {
  return {
    root,
    failureModeSchema: join(root, "schema", "failure-mode.schema.json"),
    testCaseSchema: join(root, "schema", "test-case.schema.json"),
    taxonomy: join(root, "taxonomy", "failure-modes.json"),
    fixtures: join(root, "fixtures", "synthetic-cases.json"),
  };
}
