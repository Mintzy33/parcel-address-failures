from parcel_address_failures.paths import find_repo_root
from parcel_address_failures.validate import validate_repository


def test_canonical_documents_validate() -> None:
    report = validate_repository(find_repo_root())
    assert report.ok, report.issues
    assert report.taxonomy is not None
    assert report.fixtures is not None
    assert len(report.taxonomy.modes) == 12
    assert len(report.fixtures.cases) >= 60


def test_each_failure_mode_has_at_least_five_cases() -> None:
    report = validate_repository(find_repo_root())
    assert report.ok
    assert report.taxonomy is not None
    assert report.fixtures is not None
    counts: dict[str, int] = {}
    for item in report.fixtures.cases:
        counts[item.failure_mode_id] = counts.get(item.failure_mode_id, 0) + 1
    for mode in report.taxonomy.modes:
        assert counts.get(mode.id, 0) >= 5
