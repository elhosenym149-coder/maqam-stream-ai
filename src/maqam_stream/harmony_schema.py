"""Typed, review-gated harmony contracts. No chord theory is inferred."""
from __future__ import annotations
from copy import deepcopy
from typing import Any

_REVIEWED = {"reviewed", "approved"}


def _require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def _provenance(value: Any) -> None:
    _require(isinstance(value, list) and bool(value), "provenance must be a non-empty array")
    for source in value:
        _require(isinstance(source, dict), "each provenance entry must be an object")
        for field in ("source_id", "title", "locator", "license"):
            _require(isinstance(source.get(field), str) and bool(source[field].strip()),
                     f"provenance entries require non-empty {field}")


def validate_chord_definition(record: Any) -> dict[str, Any]:
    """Validate explicit interval-cents chord voicing data."""
    _require(isinstance(record, dict), "chord definition must be an object")
    required = {"schema_version", "chord_id", "name", "intervals_cents",
                "provenance", "confidence", "review_status"}
    missing = required.difference(record)
    _require(not missing, f"missing required fields: {', '.join(sorted(missing))}")
    for field in ("schema_version", "chord_id", "name", "review_status"):
        _require(isinstance(record[field], str) and record[field].strip(),
                 f"{field} must be a non-empty string")
    intervals = record["intervals_cents"]
    _require(isinstance(intervals, list) and 2 <= len(intervals) <= 12,
             "intervals_cents must contain 2..12 voices")
    _require(all(type(x) is int and 0 <= x <= 2400 for x in intervals),
             "intervals_cents must contain integer cents in [0, 2400]")
    _require(intervals[0] == 0, "the first chord interval must be the root (0 cents)")
    _require(all(a < b for a, b in zip(intervals, intervals[1:])),
             "intervals_cents must be strictly increasing")
    inversion = record.get("inversion", 0)
    _require(type(inversion) is int and 0 <= inversion < len(intervals),
             "inversion must select an existing chord tone")
    _require(type(record["confidence"]) in (int, float) and 0 <= record["confidence"] <= 1,
             "confidence must be between 0 and 1")
    _provenance(record["provenance"])
    return deepcopy(record)


def validate_progression_definition(record: Any) -> dict[str, Any]:
    """Validate a progression of explicit chord IDs and quarter-note durations."""
    _require(isinstance(record, dict), "progression definition must be an object")
    required = {"schema_version", "progression_id", "name", "steps",
                "provenance", "confidence", "review_status"}
    missing = required.difference(record)
    _require(not missing, f"missing required fields: {', '.join(sorted(missing))}")
    for field in ("schema_version", "progression_id", "name", "review_status"):
        _require(isinstance(record[field], str) and record[field].strip(),
                 f"{field} must be a non-empty string")
    steps = record["steps"]
    _require(isinstance(steps, list) and bool(steps), "steps must be a non-empty array")
    for step in steps:
        _require(isinstance(step, dict), "each progression step must be an object")
        _require(isinstance(step.get("chord_id"), str) and step["chord_id"].strip(),
                 "each step requires an explicit chord_id")
        _require(type(step.get("duration_quarters")) is int and step["duration_quarters"] > 0,
                 "duration_quarters must be a positive integer")
        if "velocity" in step:
            _require(type(step["velocity"]) is int and 1 <= step["velocity"] <= 127,
                     "step.velocity must be an integer between 1 and 127")
    _require(type(record["confidence"]) in (int, float) and 0 <= record["confidence"] <= 1,
             "confidence must be between 0 and 1")
    _provenance(record["provenance"])
    return deepcopy(record)
