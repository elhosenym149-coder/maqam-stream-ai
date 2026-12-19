"""Explicit interval-based harmony compilation and equal-temperament MIDI rendering."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Iterable

from .harmony_schema import validate_chord_definition, validate_progression_definition

PPQ_DEFAULT = 480


@dataclass(frozen=True)
class HarmonyEvent:
    start_tick: int
    duration_ticks: int
    pitch_cents: int
    velocity: int
    chord_id: str
    voice_index: int


@dataclass(frozen=True)
class CompiledProgression:
    events: tuple[HarmonyEvent, ...]
    duration_ticks: int
    progression_id: str


def _approved(record: dict[str, Any]) -> None:
    if record["review_status"].strip().casefold() not in {"reviewed", "approved"}:
        raise ValueError("harmony record is not production-approved")


def build_chord_events(
    chord: dict[str, Any], *, root_midi: int, start_tick: int,
    duration_ticks: int, velocity: int = 80,
) -> tuple[HarmonyEvent, ...]:
    chord = validate_chord_definition(chord)
    _approved(chord)
    if type(root_midi) is not int or not 0 <= root_midi <= 127:
        raise ValueError("root_midi must be an integer between 0 and 127")
    if type(start_tick) is not int or start_tick < 0:
        raise ValueError("start_tick must be a non-negative integer")
    if type(duration_ticks) is not int or duration_ticks <= 0:
        raise ValueError("duration_ticks must be a positive integer")
    if type(velocity) is not int or not 1 <= velocity <= 127:
        raise ValueError("velocity must be an integer between 1 and 127")

    intervals = list(chord["intervals_cents"])
    inversion = chord.get("inversion", 0)
    intervals = intervals[inversion:] + [value + 1200 for value in intervals[:inversion]]
    root_cents = root_midi * 100
    events = tuple(
        HarmonyEvent(start_tick, duration_ticks, root_cents + interval,
                     velocity, chord["chord_id"], voice_index)
        for voice_index, interval in enumerate(intervals)
    )
    if any(event.pitch_cents > 12700 for event in events):
        raise ValueError("chord voicing exceeds MIDI pitch range")
    return events


def compile_progression(
    progression: dict[str, Any], chords: dict[str, dict[str, Any]], *,
    root_midi: int, start_tick: int = 0, ppq: int = PPQ_DEFAULT,
    velocity: int = 80,
) -> CompiledProgression:
    progression = validate_progression_definition(progression)
    _approved(progression)
    if type(ppq) is not int or ppq <= 0:
        raise ValueError("ppq must be a positive integer")
    if type(start_tick) is not int or start_tick < 0:
        raise ValueError("start_tick must be a non-negative integer")
    events: list[HarmonyEvent] = []
    cursor = start_tick
    for step in progression["steps"]:
        chord_id = step["chord_id"]
        chord = chords.get(chord_id)
        if chord is None:
            raise ValueError(f"progression references unknown chord_id {chord_id!r}")
        duration = step["duration_quarters"] * ppq
        events.extend(build_chord_events(
            chord, root_midi=root_midi, start_tick=cursor,
            duration_ticks=duration, velocity=step.get("velocity", velocity),
        ))
        cursor += duration
    return CompiledProgression(tuple(events), cursor - start_tick, progression["progression_id"])


def render_progression(
    compiled: CompiledProgression, track: Any, *, start_tick: int = 0,
) -> tuple[HarmonyEvent, ...]:
    """Render only semitone-aligned events; polyphonic per-note bends are not yet supported."""
    if type(start_tick) is not int or start_tick < 0:
        raise ValueError("start_tick must be a non-negative integer")
    note_writer = getattr(track, "note", None)
    if not callable(note_writer):
        raise TypeError("track must expose note(start, duration, note, velocity)")
    if any(event.pitch_cents % 100 for event in compiled.events):
        raise ValueError(
            "microtonal chord rendering requires per-note pitch channels/MPE; "
            "events remain available as exact cents"
        )
    for event in compiled.events:
        note_writer(start_tick + event.start_tick, event.duration_ticks,
                    event.pitch_cents // 100, event.velocity)
    return compiled.events
