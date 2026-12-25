#!/usr/bin/env node
import { findRepoRoot } from "./paths.js";
import { validateRepository } from "./validate.js";
import { evaluateAdapter } from "./evaluate.js";
import { formatScorecardJson, formatScorecardTable } from "./scorecard.js";
import { loadAdapter } from "./load-adapter.js";

interface CliOptions {
  command: "validate" | "bench" | "help";
  adapter?: string;
  json: boolean;
  verbose: boolean;
  failUnder?: number;
  root?: string;
}

function printHelp(): void {
  process.stdout.write(`parcel-address-failures

Usage:
  parcel-address-failures validate
  parcel-address-failures bench [--adapter naive|path] [--json] [--verbose] [--fail-under 0.8]

Commands:
  validate   Validate taxonomy and fixtures against the JSON Schemas
  bench      Run an adapter against the synthetic suite and print a scorecard
`);
}

function parseArgs(argv: string[]): CliOptions {
  const options: CliOptions = {
    command: "help",
    json: false,
    verbose: false,
  };
  const args = [...argv];
  const first = args.shift();
  if (first === "validate" || first === "bench" || first === "help") {
    options.command = first;
  } else if (first === undefined || first === "--help" || first === "-h") {
    options.command = "help";
  } else {
    throw new Error(`Unknown command: ${first}`);
  }

  while (args.length > 0) {
    const token = args.shift();
    if (token === "--json") {
      options.json = true;
    } else if (token === "--verbose") {
      options.verbose = true;
    } else if (token === "--adapter") {
      const value = args.shift();
      if (!value) {
        throw new Error("--adapter requires a value");
      }
      options.adapter = value;
    } else if (token === "--fail-under") {
      const value = args.shift();
      if (!value) {
        throw new Error("--fail-under requires a number");
      }
      options.failUnder = Number(value);
    } else if (token === "--root") {
      const value = args.shift();
      if (!value) {
        throw new Error("--root requires a path");
      }
      options.root = value;
    } else if (token === "--help" || token === "-h") {
      options.command = "help";
    } else {
      throw new Error(`Unknown argument: ${token}`);
    }
  }
  return options;
}

async function main(): Promise<number> {
  const options = parseArgs(process.argv.slice(2));
  if (options.command === "help") {
    printHelp();
    return 0;
  }

  const root = options.root ?? findRepoRoot();
  const report = validateRepository(root);
  if (!report.ok || !report.taxonomy || !report.fixtures) {
    process.stderr.write("Validation failed\n");
    for (const issue of report.issues) {
      process.stderr.write(`  ${issue.path}: ${issue.message}\n`);
    }
    return 1;
  }

  if (options.command === "validate") {
    process.stdout.write(
      `Validation passed: ${report.taxonomy.modes.length} failure modes, ${report.fixtures.cases.length} synthetic cases\n`,
    );
    return 0;
  }

  const adapter = await loadAdapter(options.adapter);
  const scorecard = await evaluateAdapter(
    adapter,
    report.taxonomy,
    report.fixtures,
  );

  if (options.json) {
    process.stdout.write(formatScorecardJson(scorecard));
  } else {
    process.stdout.write(`${formatScorecardTable(scorecard, options.verbose)}\n`);
  }

  if (
    options.failUnder !== undefined &&
    Number.isFinite(options.failUnder) &&
    scorecard.pass_rate < options.failUnder
  ) {
    return 2;
  }
  return 0;
}

main()
  .then((code) => {
    process.exitCode = code;
  })
  .catch((error: unknown) => {
    const message = error instanceof Error ? error.message : String(error);
    process.stderr.write(`${message}\n`);
    process.exitCode = 1;
  });
