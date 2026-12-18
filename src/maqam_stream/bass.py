"""Explicit, review-gated bass-pattern compilation.

Bass roots and note intervals are supplied as data. This module never infers
roots from chord names, Roman numerals, or maqam degrees.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from typing import Any

PPQ_DEFAULT = 480


def _require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def validate_bass_pattern(record: Any) -> dict[str, Any]:
    _require(isinstance(record, dict), "bass pattern must be an object")
    required = {"schema_version", "pattern_id", "name", "length_quarters",
                "events", "provenance", "confidence", "review_status"}
    missing = required.difference(record)
    _require(not missing, f"missing required fields: {', '.join(sorted(missing))}")
    for field in ("schema_version", "pattern_id", "name", "review_status"):
        _require(isinstance(record[field], str) and bool(record[field].strip()),
                 f"{field} must be a non-empty string")
    _require(type(record["length_quarters"]) is int and record["length_quarters"] > 0,
             "length_quarters must be a positive integer")
    events = record["events"]
    _require(isinstance(events, list) and bool(events), "events must be a non-empty array")
    previous_end = -1
    for event in events:
        _require(isinstance(event, dict), "each bass event must be an object")
        for field in ("start_quarters", "duration_quarters", "interval_cents", "velocity"):
            _require(type(event.get(field)) is int, f"bass event {field} must be an integer")
        start, duration = event["start_quarters"], event["duration_quarters"]
        _require(start >= 0 and duration > 0, "bass event start/duration is out of range")
        _require(start + duration <= record["length_quarters"],
                 "bass event exceeds pattern length")
        _require(start >= previous_end, "bass events must not overlap and must be time-ordered")
        _require(-2400 <= event["interval_cents"] <= 2400,
                 "interval_cents must be between -2400 and 2400")
        _require(1 <= event["velocity"] <= 127, "velocity must be between 1 and 127")
        previous_end = start + duration
    provenance = record["provenance"]
    _require(isinstance(provenance, list) and bool(provenance),
             "provenance must be a non-empty array")
    for source in provenance:
        _require(isinstance(source, dict), "each provenance entry must be an object")
        for field in ("source_id", "title", "locator", "license"):
            _require(isinstance(source.get(field), str) and bool(source[field].strip()),
                     f"provenance entries require non-empty {field}")
    _require(type(record["confidence"]) in (int, float) and 0 <= record["confidence"] <= 1,
             "confidence must be between 0 and 1")
    return deepcopy(record)


@dataclass(frozen=True)
class BassEvent:
    start_tick: int
    duration_ticks: int
    pitch_cents: int
    velocity: int
    pattern_id: str
    progression_id: str


@dataclass(frozen=True)
class CompiledBass:
    events: tuple[BassEvent, ...]
    duration_ticks: int
    progression_id: str


def _approved(record: dict[str, Any]) -> None:
    _require(record["review_status"].strip().casefold() in {"reviewed", "approved"},
             "bass record is not production-approved")


def compile_bass_progression(
    progression: dict[str, Any],
    patterns: dict[str, dict[str, Any]],
    *,
    start_tick: int = 0,
    ppq: int = PPQ_DEFAULT,
) -> CompiledBass:
    """Compile only explicit bass_root_midi + bass_pattern_id per step."""
    _require(isinstance(progression, dict), "progression must be an object")
    required = {"progression_id", "steps", "review_status", "provenance"}
    missing = required.difference(progression)
    _require(not missing, f"progression missing fields: {', '.join(sorted(missing))}")
    _approved(progression)
    _require(isinstance(progression["progression_id"], str) and progression["progression_id"].strip(),
             "progression_id must be a non-empty string")
    _require(type(start_tick) is int and start_tick >= 0, "start_tick must be non-negative")
    _require(type(ppq) is int and ppq > 0, "ppq must be positive")
    steps = progression["steps"]
    _require(isinstance(steps, list) and bool(steps), "steps must be a non-empty array")
    # Reuse the same structured provenance requirements as patterns.
    _require(isinstance(progression["provenance"], list) and bool(progression["provenance"]),
             "progression provenance must be a non-empty array")
    for source in progression["provenance"]:
        _require(isinstance(source, dict) and all(
            isinstance(source.get(k), str) and source[k].strip()
            for k in ("source_id", "title", "locator", "license")),
            "progression provenance requires source_id, title, locator, and license")
    cursor = start_tick
    output: list[BassEvent] = []
    for step in steps:
        _require(isinstance(step, dict), "each progression step must be an object")
        pattern_id = step.get("bass_pattern_id")
        root = step.get("bass_root_midi")
        duration_quarters = step.get("duration_quarters")
        _require(isinstance(pattern_id, str) and pattern_id.strip(),
                 "each bass-enabled step requires explicit bass_pattern_id")
        _require(type(root) is int and 0 <= root <= 127,
                 "each bass-enabled step requires bass_root_midi in [0, 127]")
        _require(type(duration_quarters) is int and duration_quarters > 0,
                 "each bass-enabled step requires positive duration_quarters")
        pattern = patterns.get(pattern_id)
        _require(pattern is not None, f"unknown bass_pattern_id {pattern_id!r}")
        pattern = validate_bass_pattern(pattern)
        _approved(pattern)
        _require(pattern["length_quarters"] <= duration_quarters,
                 "bass pattern is longer than its progression step")
        for item in pattern["events"]:
            pitch_cents = root * 100 + item["interval_cents"]
            _require(0 <= pitch_cents <= 12700, "bass event exceeds MIDI pitch range")
            output.append(BassEvent(
                cursor + item["start_quarters"] * ppq,
                item["duration_quarters"] * ppq,
                pitch_cents,
                item["velocity"],
                pattern_id,
                progression["progression_id"],
            ))
        cursor += duration_quarters * ppq
    return CompiledBass(tuple(output), cursor - start_tick, progression["progression_id"])


def render_bass(compiled: CompiledBass, track: Any, *, start_tick: int = 0) -> tuple[BassEvent, ...]:
    """Render semitone-aligned monophonic bass; refuse lossy microtonal output."""
    _require(type(start_tick) is int and start_tick >= 0, "start_tick must be non-negative")
    note_writer = getattr(track, "note", None)
    _require(callable(note_writer), "track must expose note(start, duration, note, velocity)")
    if any(event.pitch_cents % 100 for event in compiled.events):
        raise ValueError("microtonal bass rendering requires pitch-bend/MPE support")
    ordered = sorted(compiled.events, key=lambda event: event.start_tick)
    for previous, current in zip(ordered, ordered[1:]):
        _require(previous.start_tick + previous.duration_ticks <= current.start_tick,
                 "compiled bass events overlap")
    for event in ordered:
        note_writer(start_tick + event.start_tick, event.duration_ticks,
                    event.pitch_cents // 100, event.velocity)
    return compiled.events
