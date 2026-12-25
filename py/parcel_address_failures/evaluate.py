from __future__ import annotations

from parcel_address_failures.types import (
    ADAPTER_OUTCOMES,
    FAILURE_MODE_IDS,
    AdapterInput,
    AdapterResult,
    AddressAdapter,
    CaseScore,
    FixtureDocument,
    ModeScore,
    Scorecard,
    TaxonomyDocument,
    TestCase,
)


def _same_ids(left: list[str], right: list[str]) -> bool:
    return sorted(left) == sorted(right)


def _is_adapter_result(value: object) -> bool:
    if not isinstance(value, AdapterResult):
        return False
    if value.outcome not in ADAPTER_OUTCOMES:
        return False
    if not isinstance(value.parcel_ids, list) or not all(
        isinstance(item, str) for item in value.parcel_ids
    ):
        return False
    if value.failure_mode_id is not None and value.failure_mode_id not in FAILURE_MODE_IDS:
        return False
    if not isinstance(value.confidence, (int, float)):
        return False
    if value.normalized_address is not None and not isinstance(
        value.normalized_address, str
    ):
        return False
    return isinstance(value.notes, str)


def _to_input(test_case: TestCase) -> AdapterInput:
    return AdapterInput(
        case_id=test_case.id,
        address_strings=list(test_case.address_strings),
        county=test_case.county,
        state=test_case.state,
        context=test_case.context,
    )


def _score_case(test_case: TestCase, result: AdapterResult) -> CaseScore:
    outcome_match = result.outcome == test_case.expected_outcome
    parcel_match = _same_ids(result.parcel_ids, test_case.expected_parcel_ids)
    passed = outcome_match and parcel_match
    reason: str | None = None
    if not outcome_match and not parcel_match:
        reason = (
            f"outcome {result.outcome} != {test_case.expected_outcome}; "
            "parcel ids differ"
        )
    elif not outcome_match:
        reason = f"outcome {result.outcome} != {test_case.expected_outcome}"
    elif not parcel_match:
        reason = "parcel ids differ from the expected set"

    return CaseScore(
        case_id=test_case.id,
        failure_mode_id=test_case.failure_mode_id,
        passed=passed,
        expected_outcome=test_case.expected_outcome,
        expected_parcel_ids=list(test_case.expected_parcel_ids),
        actual_outcome=result.outcome,
        actual_parcel_ids=list(result.parcel_ids),
        actual_failure_mode_id=result.failure_mode_id,
        confidence=float(result.confidence),
        notes=result.notes,
        reason=reason,
    )


def _mode_scores(
    taxonomy: TaxonomyDocument, case_scores: list[CaseScore]
) -> list[ModeScore]:
    rows: list[ModeScore] = []
    for mode in taxonomy.modes:
        matched = [row for row in case_scores if row.failure_mode_id == mode.id]
        passed = sum(1 for row in matched if row.passed)
        count = len(matched)
        rows.append(
            ModeScore(
                failure_mode_id=mode.id,
                slug=mode.slug,
                title=mode.title,
                cases=count,
                passed=passed,
                failed=count - passed,
                pass_rate=(passed / count) if count else 0.0,
            )
        )
    return rows


def evaluate_adapter(
    adapter: AddressAdapter,
    taxonomy: TaxonomyDocument,
    fixtures: FixtureDocument,
) -> Scorecard:
    case_scores: list[CaseScore] = []
    for test_case in fixtures.cases:
        raw = adapter.resolve(_to_input(test_case))
        if not _is_adapter_result(raw):
            raise TypeError(
                f"Adapter {adapter.name} returned an invalid result for {test_case.id}"
            )
        case_scores.append(_score_case(test_case, raw))

    passed = sum(1 for row in case_scores if row.passed)
    case_count = len(case_scores)
    return Scorecard(
        adapter=adapter.name,
        schema_version=fixtures.schema_version,
        case_count=case_count,
        passed=passed,
        failed=case_count - passed,
        pass_rate=(passed / case_count) if case_count else 0.0,
        modes=_mode_scores(taxonomy, case_scores),
        cases=case_scores,
    )
