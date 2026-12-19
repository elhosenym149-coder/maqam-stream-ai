"""Structural contract for documented rhythmic-cycle (iqa') records.

Validation does not establish that a pattern is musically authentic. Records
need traceable sources and explicit human review before production use.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def validate_rhythm_record(record: Any) -> dict[str, Any]:
    """Validate and return a defensive copy of one rhythmic-cycle record."""
    _require(isinstance(record, dict), "rhythm record must be an object")
    required = {
        "schema_version", "rhythm_id", "name", "name_ar", "meter",
        "subdivisions_per_beat", "strokes", "variant_labels",
        "tempo_range_bpm", "provenance", "confidence", "review_status",
    }
    missing = required.difference(record)
    _require(not missing, f"missing required fields: {', '.join(sorted(missing))}")

    for field in ("schema_version", "rhythm_id", "name", "name_ar", "review_status"):
        _require(isinstance(record[field], str) and bool(record[field].strip()),
                 f"{field} must be a non-empty string")

    meter = record["meter"]
    _require(isinstance(meter, dict), "meter must be an object")
    numerator = meter.get("numerator")
    denominator = meter.get("denominator")
    _require(type(numerator) is int and 1 <= numerator <= 32,
             "meter.numerator must be an integer between 1 and 32")
    _require(type(denominator) is int and denominator in {1, 2, 4, 8, 16},
             "meter.denominator must be one of 1, 2, 4, 8, 16")

    subdivisions = record["subdivisions_per_beat"]
    _require(type(subdivisions) is int and 1 <= subdivisions <= 32,
             "subdivisions_per_beat must be an integer between 1 and 32")
    cycle_length = numerator * subdivisions

    strokes = record["strokes"]
    _require(isinstance(strokes, list) and strokes,
             "strokes must be a non-empty array")
    allowed_sounds = {"dum", "tak", "other", "rest"}
    allowed_accents = {"weak", "medium", "strong"}
    for stroke in strokes:
        _require(isinstance(stroke, dict), "each stroke must be an object")
        position = stroke.get("position")
        _require(type(position) is int and 0 <= position < cycle_length,
                 "stroke.position must fall inside the rhythmic cycle")
        _require(stroke.get("sound") in allowed_sounds,
                 "stroke.sound must be dum, tak, other, or rest")
        _require(stroke.get("accent") in allowed_accents,
                 "stroke.accent must be weak, medium, or strong")
        if "velocity" in stroke:
            _require(type(stroke["velocity"]) is int and 1 <= stroke["velocity"] <= 127,
                     "stroke.velocity must be an integer between 1 and 127")
        if "duration_ticks" in stroke:
            _require(type(stroke["duration_ticks"]) is int and stroke["duration_ticks"] > 0,
                     "stroke.duration_ticks must be a positive integer")
        if "articulation" in stroke:
            _require(isinstance(stroke["articulation"], str) and stroke["articulation"].strip(),
                     "stroke.articulation must be a non-empty string")
        if "variant" in stroke:
            _require(isinstance(stroke["variant"], str) and stroke["variant"].strip(),
                     "stroke.variant must be a non-empty string")

    labels = record["variant_labels"]
    _require(isinstance(labels, list), "variant_labels must be an array")
    _require(all(isinstance(x, str) and x.strip() for x in labels),
             "variant_labels entries must be non-empty strings")
    for stroke in strokes:
        if "variant" in stroke:
            _require(stroke["variant"] in labels,
                     "stroke.variant must match an entry in variant_labels")

    tempo = record["tempo_range_bpm"]
    _require(tempo is None or isinstance(tempo, dict),
             "tempo_range_bpm must be null or an object")
    if tempo is not None:
        low, high = tempo.get("min"), tempo.get("max")
        _require(type(low) in (int, float) and type(high) in (int, float)
                 and 1 <= low <= high <= 400,
                 "tempo_range_bpm requires min/max with 1 <= min <= max <= 400")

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
