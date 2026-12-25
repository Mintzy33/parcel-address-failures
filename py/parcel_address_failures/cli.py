from __future__ import annotations

import argparse
import sys
from pathlib import Path

from parcel_address_failures.evaluate import evaluate_adapter
from parcel_address_failures.load_adapter import load_adapter
from parcel_address_failures.paths import find_repo_root
from parcel_address_failures.scorecard import format_scorecard_json, format_scorecard_table
from parcel_address_failures.validate import validate_repository


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="parcel-address-failures",
        description=(
            "Validate the parcel-address-failures taxonomy and benchmark an "
            "address adapter against the synthetic suite."
        ),
    )
    parser.add_argument(
        "command",
        choices=("validate", "bench"),
        help="validate schemas or run the benchmark",
    )
    parser.add_argument(
        "--adapter",
        default="naive",
        help="naive, a .py path, or module.path:Attribute",
    )
    parser.add_argument("--json", action="store_true", help="print the scorecard as JSON")
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="include per-case failure notes in the terminal table",
    )
    parser.add_argument(
        "--fail-under",
        type=float,
        default=None,
        help="exit 2 if the pass rate is below this fraction",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="repository root containing taxonomy/ and fixtures/",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    root = args.root if args.root is not None else find_repo_root()
    report = validate_repository(root)
    if not report.ok or report.taxonomy is None or report.fixtures is None:
        sys.stderr.write("Validation failed\n")
        for issue in report.issues:
            sys.stderr.write(f"  {issue.path}: {issue.message}\n")
        return 1

    if args.command == "validate":
        sys.stdout.write(
            "Validation passed: "
            f"{len(report.taxonomy.modes)} failure modes, "
            f"{len(report.fixtures.cases)} synthetic cases\n"
        )
        return 0

    adapter = load_adapter(args.adapter)
    scorecard = evaluate_adapter(adapter, report.taxonomy, report.fixtures)
    if args.json:
        sys.stdout.write(format_scorecard_json(scorecard))
    else:
        sys.stdout.write(format_scorecard_table(scorecard, verbose=args.verbose) + "\n")

    if args.fail_under is not None and scorecard.pass_rate < args.fail_under:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
