"""Validation contract for source-backed, versioned maqam knowledge records.

This module validates structure only. It deliberately does not infer or invent
maqam theory, tuning values, melodic pathways, or performance practice.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _degree_list(value: Any, degree_count: int, field: str, minimum: int = 1) -> None:
    _require(isinstance(value, list), f"{field} must be an array")
    _require(len(value) >= minimum, f"{field} must contain at least {minimum} degree(s)")
    _require(all(type(item) is int and 0 <= item < degree_count for item in value),
             f"{field} contains an invalid degree index")


def validate_maqam_record(record: Any) -> dict[str, Any]:
    """Validate and return a defensive copy of a maqam knowledge record."""
    _require(isinstance(record, dict), "maqam record must be an object")
    required = {
        "schema_version", "maqam_id", "name", "tuning_variants", "ajnas",
        "sayr", "ghamm az_degree", "cadences", "ornaments",
        "provenance", "confidence", "review_status",
    }
    missing = required.difference(record)
    _require(not missing, f"missing required fields: {', '.join(sorted(missing))}")

    for field in ("schema_version", "maqam_id", "name", "review_status"):
        _require(isinstance(record[field], str) and bool(record[field].strip()),
                 f"{field} must be a non-empty string")

    variants = record["tuning_variants"]
    _require(isinstance(variants, list) and variants, "tuning_variants must be a non-empty array")
    variant_ids: set[str] = set()
    degree_count: int | None = None
    for variant in variants:
        _require(isinstance(variant, dict), "each tuning variant must be an object")
        _require(isinstance(variant.get("id"), str) and variant["id"].strip(),
                 "each tuning variant needs a non-empty id")
        _require(variant["id"] not in variant_ids, "tuning variant ids must be unique")
        variant_ids.add(variant["id"])
        intervals = variant.get("intervals_cents")
        _require(isinstance(intervals, list) and len(intervals) >= 3,
                 "intervals_cents must contain at least three values")
        _require(all(type(x) in (int, float) and 0 <= x < 1200 for x in intervals),
                 "intervals_cents values must be numeric and within [0, 1200)")
        _require(intervals[0] == 0, "the first interval must be the tonic (0 cents)")
        _require(all(a < b for a, b in zip(intervals, intervals[1:])),
                 "intervals_cents must be strictly increasing")
        if degree_count is None:
            degree_count = len(intervals)
        _require(len(intervals) == degree_count,
                 "all tuning variants in one record must use the same degree count")

    assert degree_count is not None
    ajnas = record["ajnas"]
    _require(isinstance(ajnas, list), "ajnas must be an array")
    for jins in ajnas:
        _require(isinstance(jins, dict), "each jins must be an object")
        _require(isinstance(jins.get("id"), str) and jins["id"].strip(),
                 "each jins needs a non-empty id")
        _degree_list(jins.get("degrees"), degree_count, "jins.degrees", minimum=3)

    sayr = record["sayr"]
    _require(isinstance(sayr, list), "sayr must be an array")
    for pathway in sayr:
        _require(isinstance(pathway, dict), "each sayr pathway must be an object")
        _require(isinstance(pathway.get("id"), str) and pathway["id"].strip(),
                 "each sayr pathway needs a non-empty id")
        _degree_list(pathway.get("degrees"), degree_count, "sayr.degrees", minimum=2)

    ghamm az = record["ghamm az_degree"]
    _require(ghamm az is None or (type(ghamm az) is int and 0 <= ghamm az < degree_count),
             "ghamm az_degree must be null or a valid degree index")

    _require(isinstance(record["cadences"], list), "cadences must be an array")
    for cadence in record["cadences"]:
        _require(isinstance(cadence, dict), "each cadence must be an object")
        _require(isinstance(cadence.get("id"), str) and cadence["id"].strip(),
                 "each cadence needs a non-empty id")
        _degree_list(cadence.get("degrees"), degree_count, "cadence.degrees", minimum=2)

    _require(isinstance(record["ornaments"], list), "ornaments must be an array")
    for ornament in record["ornaments"]:
        _require(isinstance(ornament, dict), "each ornament must be an object")
        _require(isinstance(ornament.get("id"), str) and ornament["id"].strip(),
                 "each ornament needs a non-empty id")

    sources = record["provenance"]
    _require(isinstance(sources, list) and sources,
             "provenance must contain at least one source")
    for source in sources:
        _require(isinstance(source, dict), "each provenance entry must be an object")
        for field in ("source_id", "title", "locator", "license"):
            _require(isinstance(source.get(field), str) and source[field].strip(),
                     f"provenance entries require non-empty {field}")

    confidence = record["confidence"]
    _require(type(confidence) in (int, float) and 0 <= confidence <= 1,
             "confidence must be a number between 0 and 1")
    return deepcopy(record)
