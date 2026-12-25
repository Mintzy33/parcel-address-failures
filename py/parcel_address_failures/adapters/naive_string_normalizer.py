from __future__ import annotations

import re
import unicodedata

from parcel_address_failures.types import AdapterInput, AdapterResult

_ABBREVIATIONS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bST\b"), "STREET"),
    (re.compile(r"\bRD\b"), "ROAD"),
    (re.compile(r"\bAVE\b"), "AVENUE"),
    (re.compile(r"\bDR\b"), "DRIVE"),
    (re.compile(r"\bLN\b"), "LANE"),
    (re.compile(r"\bHWY\b"), "HIGHWAY"),
    (re.compile(r"\bCT\b"), "COURT"),
    (re.compile(r"\bCIR\b"), "CIRCLE"),
    (re.compile(r"\bBLVD\b"), "BOULEVARD"),
    (re.compile(r"\bPKWY\b"), "PARKWAY"),
    (re.compile(r"\bCR\b"), "COUNTY ROAD"),
    (re.compile(r"\bP\s*O\s*BOX\b"), "PO BOX"),
    (re.compile(r"\bP\.O\.\s*BOX\b"), "PO BOX"),
)


def naive_normalize(value: str) -> str:
    text = unicodedata.normalize("NFKC", value).upper()
    text = re.sub(r"[.,#]", " ", text)
    text = text.replace("-", " ")
    text = re.sub(r"\s+", " ", text).strip()
    for pattern, replacement in _ABBREVIATIONS:
        text = pattern.sub(replacement, text)
    return re.sub(r"\s+", " ", text).strip()


def _is_mailing_only(normalized: str) -> bool:
    return bool(
        re.search(r"\bPO BOX\b", normalized)
        or re.search(r"\bRR\s+\d+\s+BOX\b", normalized)
        or re.search(r"\bRURAL ROUTE\b", normalized)
    )


def _looks_unnumbered(normalized: str) -> bool:
    return bool(
        re.search(r"\bVACANT\b", normalized)
        or re.search(r"\bTBD\b", normalized)
        or re.search(r"\bUNADDRESSED\b", normalized)
        or re.search(r"\bNEW CONSTRUCTION\b", normalized)
        or re.search(r"\bLOT ONLY\b", normalized)
        or re.search(r"^0\b", normalized)
    )


class NaiveStringNormalizer:
    name = "naive-string-normalizer"

    def resolve(self, payload: AdapterInput) -> AdapterResult:
        primary = payload.address_strings[0] if payload.address_strings else ""
        normalized = naive_normalize(primary)

        if _is_mailing_only(normalized):
            return AdapterResult(
                outcome="street_geocode",
                parcel_ids=[],
                failure_mode_id=None,
                confidence=0.91,
                normalized_address=normalized,
                notes=(
                    "Treated the PO Box or rural-route box as a successful "
                    "delivery-point geocode."
                ),
            )

        if _looks_unnumbered(normalized):
            return AdapterResult(
                outcome="street_geocode",
                parcel_ids=[],
                failure_mode_id=None,
                confidence=0.62,
                normalized_address=normalized,
                notes=(
                    "Interpolated a road-level point because the string had no "
                    "usable house number."
                ),
            )

        if len(payload.address_strings) > 1:
            second = naive_normalize(payload.address_strings[1])
            if second != normalized:
                return AdapterResult(
                    outcome="street_geocode",
                    parcel_ids=[],
                    failure_mode_id=None,
                    confidence=0.74,
                    normalized_address=normalized,
                    notes=(
                        "Normalized the first string only and treated alias or "
                        "directional variants as different streets."
                    ),
                )

        return AdapterResult(
            outcome="street_geocode",
            parcel_ids=[],
            failure_mode_id=None,
            confidence=0.86,
            normalized_address=normalized,
            notes=(
                "Uppercased, stripped punctuation, expanded common abbreviations, "
                "and emitted one street geocode."
            ),
        )
