import type { Scorecard } from "./types.js";

function pct(rate: number): string {
  return `${(rate * 100).toFixed(1)}%`;
}

function pad(value: string, width: number): string {
  if (value.length >= width) {
    return value.slice(0, width);
  }
  return value + " ".repeat(width - value.length);
}

function padLeft(value: string, width: number): string {
  if (value.length >= width) {
    return value;
  }
  return " ".repeat(width - value.length) + value;
}

export function formatScorecardTable(
  scorecard: Scorecard,
  verbose = false,
): string {
  const lines: string[] = [];
  lines.push(
    `parcel-address-failures  adapter=${scorecard.adapter}  cases=${scorecard.case_count}`,
  );
  lines.push("");
  lines.push(
    `${pad("ID", 6)} ${pad("Failure mode", 56)} ${padLeft("N", 3)} ${padLeft("Pass", 5)} ${padLeft("Fail", 5)} ${padLeft("Rate", 7)}`,
  );
  lines.push("-".repeat(88));

  for (const mode of scorecard.modes) {
    lines.push(
      `${pad(mode.failure_mode_id, 6)} ${pad(mode.title, 56)} ${padLeft(String(mode.cases), 3)} ${padLeft(String(mode.passed), 5)} ${padLeft(String(mode.failed), 5)} ${padLeft(pct(mode.pass_rate), 7)}`,
    );
  }

  lines.push("-".repeat(88));
  lines.push(
    `${pad("TOTAL", 6)} ${pad("", 56)} ${padLeft(String(scorecard.case_count), 3)} ${padLeft(String(scorecard.passed), 5)} ${padLeft(String(scorecard.failed), 5)} ${padLeft(pct(scorecard.pass_rate), 7)}`,
  );

  if (verbose) {
    lines.push("");
    lines.push("Failed cases");
    for (const row of scorecard.cases.filter((item) => !item.passed)) {
      lines.push(
        `  ${row.case_id}  ${row.reason ?? "failed"}  actual=${row.actual_outcome}  confidence=${row.confidence.toFixed(2)}`,
      );
      lines.push(`    ${row.notes}`);
    }
  }

  return lines.join("\n");
}

export function formatScorecardJson(scorecard: Scorecard): string {
  return `${JSON.stringify(scorecard, null, 2)}\n`;
}
