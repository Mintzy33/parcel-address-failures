from __future__ import annotations

import json
from dataclasses import asdict

from parcel_address_failures.types import Scorecard


def _pct(rate: float) -> str:
    return f"{rate * 100:.1f}%"


def _pad(value: str, width: int) -> str:
    if len(value) >= width:
        return value[:width]
    return value + (" " * (width - len(value)))


def _pad_left(value: str, width: int) -> str:
    if len(value) >= width:
        return value
    return (" " * (width - len(value))) + value


def format_scorecard_table(scorecard: Scorecard, verbose: bool = False) -> str:
    lines: list[str] = [
        (
            f"parcel-address-failures  adapter={scorecard.adapter}  "
            f"cases={scorecard.case_count}"
        ),
        "",
        (
            f"{_pad('ID', 6)} {_pad('Failure mode', 56)} {_pad_left('N', 3)} "
            f"{_pad_left('Pass', 5)} {_pad_left('Fail', 5)} {_pad_left('Rate', 7)}"
        ),
        "-" * 88,
    ]
    for mode in scorecard.modes:
        lines.append(
            f"{_pad(mode.failure_mode_id, 6)} {_pad(mode.title, 56)} "
            f"{_pad_left(str(mode.cases), 3)} {_pad_left(str(mode.passed), 5)} "
            f"{_pad_left(str(mode.failed), 5)} {_pad_left(_pct(mode.pass_rate), 7)}"
        )
    lines.append("-" * 88)
    lines.append(
        f"{_pad('TOTAL', 6)} {_pad('', 56)} {_pad_left(str(scorecard.case_count), 3)} "
        f"{_pad_left(str(scorecard.passed), 5)} {_pad_left(str(scorecard.failed), 5)} "
        f"{_pad_left(_pct(scorecard.pass_rate), 7)}"
    )
    if verbose:
        lines.append("")
        lines.append("Failed cases")
        for row in scorecard.cases:
            if row.passed:
                continue
            lines.append(
                f"  {row.case_id}  {row.reason or 'failed'}  "
                f"actual={row.actual_outcome}  confidence={row.confidence:.2f}"
            )
            lines.append(f"    {row.notes}")
    return "\n".join(lines)


def format_scorecard_json(scorecard: Scorecard) -> str:
    return json.dumps(asdict(scorecard), indent=2) + "\n"
