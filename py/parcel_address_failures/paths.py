from __future__ import annotations

import os
from pathlib import Path

MARKER = Path("taxonomy") / "failure-modes.json"


def find_repo_root(start: Path | None = None) -> Path:
    env_root = os.environ.get("PARCEL_ADDRESS_FAILURES_ROOT")
    if env_root:
        resolved = Path(env_root).expanduser().resolve()
        if (resolved / MARKER).is_file():
            return resolved
        raise FileNotFoundError(
            f"PARCEL_ADDRESS_FAILURES_ROOT does not contain {MARKER}: {resolved}"
        )

    candidates: list[Path] = []
    if start is not None:
        candidates.append(start.resolve())
    candidates.append(Path.cwd().resolve())
    candidates.append(Path(__file__).resolve().parent)

    for candidate in candidates:
        current = candidate
        for _ in range(8):
            if (current / MARKER).is_file():
                return current
            if current.parent == current:
                break
            current = current.parent

    raise FileNotFoundError(
        "Could not find the parcel-address-failures repository root. "
        "Run from the repo or set PARCEL_ADDRESS_FAILURES_ROOT."
    )


def repo_paths(root: Path | None = None) -> dict[str, Path]:
    base = root if root is not None else find_repo_root()
    return {
        "root": base,
        "failure_mode_schema": base / "schema" / "failure-mode.schema.json",
        "test_case_schema": base / "schema" / "test-case.schema.json",
        "taxonomy": base / "taxonomy" / "failure-modes.json",
        "fixtures": base / "fixtures" / "synthetic-cases.json",
    }
