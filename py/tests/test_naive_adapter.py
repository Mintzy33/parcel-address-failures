from parcel_address_failures.adapters.naive_string_normalizer import (
    NaiveStringNormalizer,
    naive_normalize,
)
from parcel_address_failures.types import AdapterInput


def test_naive_normalize_expands_abbreviations() -> None:
    assert (
        naive_normalize("91014 CR 18, Westmere, CO 99901")
        == "91014 COUNTY ROAD 18 WESTMERE CO 99901"
    )


def test_po_box_is_treated_as_high_confidence_geocode() -> None:
    result = NaiveStringNormalizer().resolve(
        AdapterInput(
            case_id="SYN-FM05-01",
            address_strings=["PO Box 91014, Westmere, CO 99901"],
            county="Westmere",
            state="CO",
        )
    )
    assert result.outcome == "street_geocode"
    assert result.parcel_ids == []
    assert result.confidence >= 0.9


def test_aliases_are_not_collapsed() -> None:
    result = NaiveStringNormalizer().resolve(
        AdapterInput(
            case_id="SYN-FM01-01",
            address_strings=[
                "91014 County Road 18, Westmere, CO 99901",
                "91014 CO-18, Westmere, CO 99901",
            ],
            county="Westmere",
            state="CO",
        )
    )
    assert result.outcome == "street_geocode"
    assert "alias" in result.notes or "first string" in result.notes
