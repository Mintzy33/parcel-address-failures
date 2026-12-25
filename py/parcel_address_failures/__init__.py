"""Evaluator harness for the parcel-address-failures benchmark."""

from parcel_address_failures.adapters.naive_string_normalizer import (
    NaiveStringNormalizer,
    naive_normalize,
)
from parcel_address_failures.evaluate import evaluate_adapter
from parcel_address_failures.paths import find_repo_root
from parcel_address_failures.scorecard import format_scorecard_json, format_scorecard_table
from parcel_address_failures.validate import validate_repository

__all__ = [
    "NaiveStringNormalizer",
    "evaluate_adapter",
    "find_repo_root",
    "format_scorecard_json",
    "format_scorecard_table",
    "naive_normalize",
    "validate_repository",
]

__version__ = "1.0.0"
