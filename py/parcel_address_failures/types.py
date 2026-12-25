from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Protocol

FailureModeId = Literal[
    "FM-01",
    "FM-02",
    "FM-03",
    "FM-04",
    "FM-05",
    "FM-06",
    "FM-07",
    "FM-08",
    "FM-09",
    "FM-10",
    "FM-11",
    "FM-12",
]

FAILURE_MODE_IDS: tuple[FailureModeId, ...] = (
    "FM-01",
    "FM-02",
    "FM-03",
    "FM-04",
    "FM-05",
    "FM-06",
    "FM-07",
    "FM-08",
    "FM-09",
    "FM-10",
    "FM-11",
    "FM-12",
)

ExpectedOutcome = Literal[
    "resolved_to_parcels",
    "unresolved_unaddressed",
    "rejected_mailing_address",
    "ambiguous_needs_parcel_key",
    "stale_address_superseded",
]

AdapterOutcome = Literal[
    "resolved_to_parcels",
    "unresolved_unaddressed",
    "rejected_mailing_address",
    "ambiguous_needs_parcel_key",
    "stale_address_superseded",
    "street_geocode",
    "unresolved",
]

ADAPTER_OUTCOMES: tuple[AdapterOutcome, ...] = (
    "resolved_to_parcels",
    "unresolved_unaddressed",
    "rejected_mailing_address",
    "ambiguous_needs_parcel_key",
    "stale_address_superseded",
    "street_geocode",
    "unresolved",
)

Severity = Literal["critical", "high", "medium"]


@dataclass(frozen=True)
class FailureMode:
    id: FailureModeId
    slug: str
    title: str
    severity: Severity
    symptoms: list[str]
    why_naive_geocoders_fail: str
    parcel_first_resolution_rule: str


@dataclass(frozen=True)
class TaxonomyDocument:
    schema_version: str
    title: str
    modes: list[FailureMode]


@dataclass(frozen=True)
class CaseContext:
    zip: str | None = None
    postal_city: str | None = None
    situs_city: str | None = None
    known_apn: str | None = None
    mailing_address: str | None = None
    legal_description: str | None = None
    related_parcel_ids: list[str] | None = None
    superseded_address: str | None = None
    current_situs_address: str | None = None


@dataclass(frozen=True)
class TestCase:
    id: str
    failure_mode_id: FailureModeId
    address_strings: list[str]
    county: str
    state: str
    expected_outcome: ExpectedOutcome
    expected_parcel_ids: list[str]
    resolution_notes: str
    context: CaseContext | None = None


@dataclass(frozen=True)
class FixtureDocument:
    schema_version: str
    title: str
    synthetic_notice: str
    cases: list[TestCase]


@dataclass(frozen=True)
class AdapterInput:
    case_id: str
    address_strings: list[str]
    county: str
    state: str
    context: CaseContext | None = None


@dataclass
class AdapterResult:
    outcome: AdapterOutcome
    parcel_ids: list[str]
    failure_mode_id: FailureModeId | None
    confidence: float
    normalized_address: str | None
    notes: str


class AddressAdapter(Protocol):
    name: str

    def resolve(self, payload: AdapterInput) -> AdapterResult: ...


@dataclass
class CaseScore:
    case_id: str
    failure_mode_id: FailureModeId
    passed: bool
    expected_outcome: ExpectedOutcome
    expected_parcel_ids: list[str]
    actual_outcome: AdapterOutcome
    actual_parcel_ids: list[str]
    actual_failure_mode_id: FailureModeId | None
    confidence: float
    notes: str
    reason: str | None


@dataclass
class ModeScore:
    failure_mode_id: FailureModeId
    slug: str
    title: str
    cases: int
    passed: int
    failed: int
    pass_rate: float


@dataclass
class Scorecard:
    adapter: str
    schema_version: str
    case_count: int
    passed: int
    failed: int
    pass_rate: float
    modes: list[ModeScore] = field(default_factory=list)
    cases: list[CaseScore] = field(default_factory=list)
