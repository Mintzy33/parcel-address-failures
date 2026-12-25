from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from parcel_address_failures.paths import repo_paths
from parcel_address_failures.types import (
    FAILURE_MODE_IDS,
    CaseContext,
    FailureMode,
    FixtureDocument,
    TaxonomyDocument,
    TestCase,
)


@dataclass
class ValidationIssue:
    path: str
    message: str


@dataclass
class ValidationReport:
    ok: bool
    issues: list[ValidationIssue] = field(default_factory=list)
    taxonomy: TaxonomyDocument | None = None
    fixtures: FixtureDocument | None = None


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _schema_issues(schema: dict[str, Any], instance: Any) -> list[ValidationIssue]:
    validator = Draft202012Validator(schema)
    issues: list[ValidationIssue] = []
    for error in sorted(validator.iter_errors(instance), key=lambda item: list(item.path)):
        path = "/" + "/".join(str(part) for part in error.path) if error.path else "/"
        issues.append(ValidationIssue(path=path, message=error.message))
    return issues


def _parse_taxonomy(raw: dict[str, Any]) -> TaxonomyDocument:
    modes = [
        FailureMode(
            id=mode["id"],
            slug=mode["slug"],
            title=mode["title"],
            severity=mode["severity"],
            symptoms=list(mode["symptoms"]),
            why_naive_geocoders_fail=mode["why_naive_geocoders_fail"],
            parcel_first_resolution_rule=mode["parcel_first_resolution_rule"],
        )
        for mode in raw["modes"]
    ]
    return TaxonomyDocument(
        schema_version=raw["schema_version"],
        title=raw["title"],
        modes=modes,
    )


def _parse_context(raw: dict[str, Any] | None) -> CaseContext | None:
    if raw is None:
        return None
    return CaseContext(
        zip=raw.get("zip"),
        postal_city=raw.get("postal_city"),
        situs_city=raw.get("situs_city"),
        known_apn=raw.get("known_apn"),
        mailing_address=raw.get("mailing_address"),
        legal_description=raw.get("legal_description"),
        related_parcel_ids=raw.get("related_parcel_ids"),
        superseded_address=raw.get("superseded_address"),
        current_situs_address=raw.get("current_situs_address"),
    )


def _parse_fixtures(raw: dict[str, Any]) -> FixtureDocument:
    cases = [
        TestCase(
            id=item["id"],
            failure_mode_id=item["failure_mode_id"],
            address_strings=list(item["address_strings"]),
            county=item["county"],
            state=item["state"],
            expected_outcome=item["expected_outcome"],
            expected_parcel_ids=list(item["expected_parcel_ids"]),
            resolution_notes=item["resolution_notes"],
            context=_parse_context(item.get("context")),
        )
        for item in raw["cases"]
    ]
    return FixtureDocument(
        schema_version=raw["schema_version"],
        title=raw["title"],
        synthetic_notice=raw["synthetic_notice"],
        cases=cases,
    )


def _integrity_issues(
    taxonomy: TaxonomyDocument, fixtures: FixtureDocument
) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    mode_ids = [mode.id for mode in taxonomy.modes]
    unique_mode_ids = set(mode_ids)
    if len(unique_mode_ids) != len(mode_ids):
        issues.append(ValidationIssue("/modes", "failure mode ids must be unique"))
    for expected in FAILURE_MODE_IDS:
        if expected not in unique_mode_ids:
            issues.append(ValidationIssue("/modes", f"missing failure mode {expected}"))

    slugs = [mode.slug for mode in taxonomy.modes]
    if len(set(slugs)) != len(slugs):
        issues.append(ValidationIssue("/modes", "failure mode slugs must be unique"))

    case_ids = [item.id for item in fixtures.cases]
    if len(set(case_ids)) != len(case_ids):
        issues.append(ValidationIssue("/cases", "test case ids must be unique"))

    counts: dict[str, int] = {}
    for item in fixtures.cases:
        if item.failure_mode_id not in unique_mode_ids:
            issues.append(
                ValidationIssue(
                    f"/cases/{item.id}",
                    f"unknown failure_mode_id {item.failure_mode_id}",
                )
            )
        prefix = item.id[4:8]
        expected_prefix = item.failure_mode_id.replace("-", "")
        if prefix != expected_prefix:
            issues.append(
                ValidationIssue(
                    f"/cases/{item.id}",
                    f"case id prefix {prefix} does not match {item.failure_mode_id}",
                )
            )
        counts[item.failure_mode_id] = counts.get(item.failure_mode_id, 0) + 1

    for mode_id in FAILURE_MODE_IDS:
        count = counts.get(mode_id, 0)
        if count < 5:
            issues.append(
                ValidationIssue(
                    "/cases",
                    f"{mode_id} has {count} cases; at least 5 are required",
                )
            )
    return issues


def validate_repository(root: Path | None = None) -> ValidationReport:
    paths = repo_paths(root)
    taxonomy_schema = _read_json(paths["failure_mode_schema"])
    fixture_schema = _read_json(paths["test_case_schema"])
    taxonomy_raw = _read_json(paths["taxonomy"])
    fixtures_raw = _read_json(paths["fixtures"])

    issues = _schema_issues(taxonomy_schema, taxonomy_raw)
    issues.extend(_schema_issues(fixture_schema, fixtures_raw))
    if issues:
        return ValidationReport(ok=False, issues=issues)

    taxonomy = _parse_taxonomy(taxonomy_raw)
    fixtures = _parse_fixtures(fixtures_raw)
    issues = _integrity_issues(taxonomy, fixtures)
    if issues:
        return ValidationReport(
            ok=False, issues=issues, taxonomy=taxonomy, fixtures=fixtures
        )
    return ValidationReport(ok=True, issues=[], taxonomy=taxonomy, fixtures=fixtures)
