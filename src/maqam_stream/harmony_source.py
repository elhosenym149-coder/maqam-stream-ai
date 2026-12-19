"""Lossless, research-only normalization for MAQAM DAW harmony vocabulary.

This module tokenizes source notation but never resolves Roman numerals to pitches,
chord IDs, harmonic functions, or bar durations.
"""
from __future__ import annotations

from copy import deepcopy
import re
from typing import Any

_ROMAN = {"I", "II", "III", "IV", "V", "VI", "VII"}


def normalize_source_chord(record_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Expose source semitone arrays as candidates without production promotion."""
    name = payload.get("name")
    names = name if isinstance(name, dict) else {}
    semitones = payload.get("semitones")
    valid = (
        isinstance(semitones, list)
        and len(semitones) >= 2
        and all(type(value) is int and 0 <= value <= 24 for value in semitones)
        and semitones[0] == 0
        and all(left < right for left, right in zip(semitones, semitones[1:]))
    )
    return {
        "record_type": "source_chord_candidate",
        "source_chord_id": record_id,
        "name_ar": names.get("ar"),
        "name_en": names.get("en"),
        "semitones_source": deepcopy(semitones),
        "candidate_intervals_cents": [value * 100 for value in semitones] if valid else None,
        "mapping_status": "candidate_only_requires_expert_review" if valid else "unresolved_invalid_semitone_array",
        "review_required": True,
        "source_payload": deepcopy(payload),
    }


def parse_chord_symbol(token: str) -> dict[str, Any]:
    """Lexically split a Roman-numeral-like symbol; do not infer its harmony."""
    if not isinstance(token, str) or not token:
        return {"raw": token, "parse_status": "unresolved"}
    match = re.fullmatch(r"(?P<accidental>[#b]?)(?P<degree>[ivIV]+)(?P<suffix>[A-Za-z0-9#b]*)", token)
    if match is None:
        return {"raw": token, "parse_status": "unresolved"}
    degree = match.group("degree")
    if degree.upper() not in _ROMAN:
        return {"raw": token, "parse_status": "unresolved"}
    suffix = match.group("suffix")
    repeat = 1
    repeat_match = re.search(r"x([1-9][0-9]*)$", suffix)
    if repeat_match:
        repeat = int(repeat_match.group(1))
        suffix = suffix[:repeat_match.start()]
    return {
        "raw": token,
        "accidental": match.group("accidental") or None,
        "roman_degree": degree,
        "quality_extension_suffix_source": suffix,
        "repeat_count_source": repeat,
        "parse_status": "symbolic_unresolved",
    }


def parse_progression_formula(formula: str) -> dict[str, Any]:
    """Split a hyphen-delimited Roman-numeral-like formula without resolving it.

    This is lexical analysis only: terms remain symbolic and receive no root,
    chord quality, tonal function, timing, or MIDI interpretation.
    """
    if not isinstance(formula, str) or not formula.strip():
        return {"raw": formula, "terms": [], "parse_status": "unresolved"}
    raw = formula.strip()
    parts = raw.split("-")
    terms = [parse_chord_symbol(part) for part in parts]
    valid = all(part and item["parse_status"] == "symbolic_unresolved"
                for part, item in zip(parts, terms))
    return {
        "raw": formula,
        "terms": terms,
        "separator": "-",
        "parse_status": "symbolic_unresolved" if valid else "unresolved",
        "review_required": True,
    }


def normalize_source_progression(record_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Preserve source units and tokenize symbols without assigning durations."""
    name = payload.get("name")
    names = name if isinstance(name, dict) else {}
    bars = payload.get("bars")
    units = []
    if isinstance(bars, list):
        for index, raw in enumerate(bars):
            tokens = raw.split() if isinstance(raw, str) else []
            parsed = [parse_chord_symbol(token) for token in tokens]
            units.append({
                "source_unit_index": index,
                "raw": deepcopy(raw),
                "tokens": parsed,
                "parse_status": (
                    "symbolic_unresolved"
                    if tokens and all(item["parse_status"] == "symbolic_unresolved" for item in parsed)
                    else "unresolved"
                ),
            })
    return {
        "record_type": "source_progression_candidate",
        "source_progression_id": record_id,
        "name_ar": names.get("ar"),
        "name_en": names.get("en"),
        "source_units": units,
        "todo_source": deepcopy(payload.get("todo")),
        "verify_source": deepcopy(payload.get("verify")),
        "notes_source": deepcopy(payload.get("notes")),
        "mapping_status": "symbolic_only_requires_harmonic_review",
        "review_required": True,
        "source_payload": deepcopy(payload),
    }
