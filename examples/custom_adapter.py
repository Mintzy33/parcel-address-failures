"""Example custom adapter.

Run from the repository root after installing the Python package:

    python -m parcel_address_failures bench --adapter examples.custom_adapter:Adapter
"""

from __future__ import annotations

from parcel_address_failures.types import AdapterInput, AdapterResult


class Adapter:
    name = "example-unresolved"

    def resolve(self, payload: AdapterInput) -> AdapterResult:
        primary = payload.address_strings[0] if payload.address_strings else None
        return AdapterResult(
            outcome="unresolved",
            parcel_ids=[],
            failure_mode_id=None,
            confidence=0.0,
            normalized_address=primary,
            notes="Example adapter that refuses every case.",
        )
