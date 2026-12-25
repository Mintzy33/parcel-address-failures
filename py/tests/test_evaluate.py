from parcel_address_failures.adapters.naive_string_normalizer import NaiveStringNormalizer
from parcel_address_failures.evaluate import evaluate_adapter
from parcel_address_failures.paths import find_repo_root
from parcel_address_failures.scorecard import format_scorecard_table
from parcel_address_failures.types import AdapterInput, AdapterResult
from parcel_address_failures.validate import validate_repository


class OracleAdapter:
    name = "oracle-fixture-reader"

    def __init__(self, outcomes: dict[str, tuple[str, list[str]]]) -> None:
        self._outcomes = outcomes

    def resolve(self, payload: AdapterInput) -> AdapterResult:
        outcome, parcel_ids = self._outcomes[payload.case_id]
        return AdapterResult(
            outcome=outcome,  # type: ignore[arg-type]
            parcel_ids=list(parcel_ids),
            failure_mode_id=None,
            confidence=1.0,
            normalized_address=payload.address_strings[0],
            notes="oracle",
        )


def test_naive_adapter_fails_every_parcel_first_case() -> None:
    report = validate_repository(find_repo_root())
    assert report.ok
    assert report.taxonomy is not None
    assert report.fixtures is not None
    scorecard = evaluate_adapter(
        NaiveStringNormalizer(), report.taxonomy, report.fixtures
    )
    assert scorecard.adapter == "naive-string-normalizer"
    assert scorecard.case_count == len(report.fixtures.cases)
    assert len(scorecard.modes) == 12
    assert scorecard.passed == 0
    assert scorecard.failed == scorecard.case_count
    assert all(row.actual_outcome == "street_geocode" for row in scorecard.cases)
    table = format_scorecard_table(scorecard)
    assert "FM-01" in table
    assert "TOTAL" in table
    assert "naive-string-normalizer" in table


def test_oracle_adapter_scores_perfectly() -> None:
    report = validate_repository(find_repo_root())
    assert report.taxonomy is not None
    assert report.fixtures is not None
    outcomes = {
        item.id: (item.expected_outcome, item.expected_parcel_ids)
        for item in report.fixtures.cases
    }
    scorecard = evaluate_adapter(
        OracleAdapter(outcomes), report.taxonomy, report.fixtures
    )
    assert scorecard.passed == scorecard.case_count
    assert scorecard.pass_rate == 1.0
