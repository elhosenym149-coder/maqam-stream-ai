"""Lossless source-skeleton parsing and review-gated rhythm event compilation."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Any

from .rhythm_schema import validate_rhythm_record


@dataclass(frozen=True)
class RawRhythmToken:
    symbol: str
    ordinal: int
    source_offset: int


@dataclass(frozen=True)
class RawRhythmSkeleton:
    raw: str
    tokens: tuple[RawRhythmToken, ...]
    semantic_status: str = "unresolved"


@dataclass(frozen=True)
class RhythmMidiEvent:
    tick: int
    note: int
    velocity: int
    duration: int
    position: Fraction
    sound: str
    articulation: str | None = None
    variant: str | None = None


def parse_raw_skeleton(raw: str) -> RawRhythmSkeleton:
    """Preserve exact source text and offsets; whitespace is not an event."""
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("raw rhythm skeleton must be a non-empty string")
    tokens = tuple(
        RawRhythmToken(char, len([c for c in raw[:offset] if not c.isspace()]), offset)
        for offset, char in enumerate(raw) if not char.isspace()
    )
    return RawRhythmSkeleton(raw, tokens)


def validate_skeleton_grid(
    skeleton: RawRhythmSkeleton,
    numerator: int,
    denominator: int,
    subdivisions_per_beat: int,
    *,
    expected_slots: int | None = None,
) -> tuple[str, ...]:
    """Validate meter/grid shape only; never infer a symbol's musical meaning."""
    if type(numerator) is not int or not 1 <= numerator <= 32:
        raise ValueError("meter numerator must be an integer between 1 and 32")
    if type(denominator) is not int or denominator not in {1, 2, 4, 8, 16}:
        raise ValueError("meter denominator must be one of 1, 2, 4, 8, 16")
    if type(subdivisions_per_beat) is not int or not 1 <= subdivisions_per_beat <= 32:
        raise ValueError("subdivisions_per_beat must be an integer between 1 and 32")
    slots = numerator * subdivisions_per_beat
    if expected_slots is not None:
        if type(expected_slots) is not int or expected_slots <= 0:
            raise ValueError("expected_slots must be a positive integer")
        if len(skeleton.tokens) != expected_slots:
            raise ValueError(
                f"skeleton has {len(skeleton.tokens)} tokens; expected {expected_slots}"
            )
    if len(skeleton.tokens) > slots:
        return (f"skeleton contains {len(skeleton.tokens)} tokens for a {slots}-slot grid",)
    return ()


def compile_reviewed_rhythm(
    record: dict[str, Any],
    *,
    ppq: int = 480,
    velocity_by_accent: dict[str, int] | None = None,
    note_by_sound: dict[str, int] | None = None,
    duration_ticks: int | None = None,
) -> tuple[RhythmMidiEvent, ...]:
    """Compile reviewed normalized strokes only; raw symbols are never accepted."""
    validated = validate_rhythm_record(record)
    if validated["review_status"].strip().casefold() not in {"reviewed", "approved"}:
        raise ValueError("rhythm record is not production-approved")
    if type(ppq) is not int or ppq <= 0:
        raise ValueError("ppq must be a positive integer")

    meter = validated["meter"]
    subdivisions = validated["subdivisions_per_beat"]
    slot_ticks_fraction = Fraction(ppq * 4, meter["denominator"] * subdivisions)
    if slot_ticks_fraction.denominator != 1:
        raise ValueError("PPQ cannot represent this rhythm subdivision exactly")
    slot_ticks = int(slot_ticks_fraction)

    velocities = velocity_by_accent or {"weak": 52, "medium": 82, "strong": 108}
    notes = note_by_sound or {"dum": 36, "tak": 38}
    default_duration = (
        duration_ticks if duration_ticks is not None else max(1, slot_ticks * 3 // 4)
    )
    if type(default_duration) is not int or default_duration <= 0:
        raise ValueError("duration_ticks must be a positive integer")

    events: list[RhythmMidiEvent] = []
    seen: set[tuple[int, str]] = set()
    for stroke in validated["strokes"]:
        position = stroke["position"]
        sound = stroke["sound"]
        identity = (position, sound)
        if identity in seen:
            raise ValueError(
                f"duplicate rhythm event at position {position} for sound {sound!r}"
            )
        seen.add(identity)
        if sound == "rest":
            continue
        if sound not in notes:
            raise ValueError(f"sound {sound!r} has no explicit MIDI note mapping")
        note = notes[sound]
        if type(note) is not int or not 0 <= note <= 127:
            raise ValueError(f"MIDI note mapping for {sound!r} must be between 0 and 127")
        velocity = stroke.get("velocity", velocities.get(stroke["accent"]))
        if type(velocity) is not int or not 1 <= velocity <= 127:
            raise ValueError(
                f"accent {stroke['accent']!r} requires a velocity from 1 to 127"
            )
        event_duration = stroke.get("duration_ticks", default_duration)
        events.append(RhythmMidiEvent(
            tick=position * slot_ticks,
            note=note,
            velocity=velocity,
            duration=event_duration,
            position=Fraction(position, subdivisions),
            sound=sound,
            articulation=stroke.get("articulation"),
            variant=stroke.get("variant"),
        ))

    ordered = tuple(sorted(events, key=lambda event: (
        event.tick, event.note, event.sound
    )))
    previous_end_by_note: dict[int, int] = {}
    for event in ordered:
        previous_end = previous_end_by_note.get(event.note)
        if previous_end is not None and event.tick < previous_end:
            raise ValueError(
                f"overlapping MIDI events for note {event.note} at tick {event.tick}"
            )
        previous_end_by_note[event.note] = event.tick + event.duration
    return ordered


def render_reviewed_rhythm(
    record: dict[str, Any],
    track: Any,
    *,
    start_tick: int = 0,
    ppq: int = 480,
    note_by_sound: dict[str, int] | None = None,
) -> tuple[RhythmMidiEvent, ...]:
    """Render only review-approved compiled events to a MidiTrack-like object."""
    if type(start_tick) is not int or start_tick < 0:
        raise ValueError("start_tick must be a non-negative integer")
    note_writer = getattr(track, "note", None)
    if not callable(note_writer):
        raise TypeError("track must expose note(start, duration, note, velocity)")
    events = compile_reviewed_rhythm(
        record, ppq=ppq, note_by_sound=note_by_sound
    )
    for event in events:
        note_writer(
            start_tick + event.tick, event.duration, event.note, event.velocity
        )
    return events
