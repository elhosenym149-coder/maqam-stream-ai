"""Deterministic phrase builder using generic contour grammar.

This is intentionally not a maqam sayr interpreter. It creates coherent,
repeatable phrase shapes from supplied scale degrees until reviewed maqam
records provide source-backed sayr and cadence material.
"""
from __future__ import annotations

from dataclasses import dataclass
import random

from .performance import InstrumentProfile, PerformanceEvent, validate_performance
from .scale import ScaleDefinition


@dataclass(frozen=True)
class PhraseNote:
    tick: int
    duration: int
    degree: int
    octave: int
    velocity_factor: float

    def __post_init__(self) -> None:
        if type(self.tick) is not int or self.tick < 0:
            raise ValueError("phrase note tick must be a non-negative integer")
        if type(self.duration) is not int or self.duration <= 0:
            raise ValueError("phrase note duration must be a positive integer")
        if type(self.degree) is not int or self.degree < 0:
            raise ValueError("phrase note degree must be a non-negative integer")
        if type(self.octave) is not int or self.octave < 0:
            raise ValueError("phrase note octave must be a non-negative integer")
        if isinstance(self.velocity_factor, bool) or not isinstance(self.velocity_factor, (int, float)) or not 0 <= self.velocity_factor <= 1:
            raise ValueError("velocity_factor must be numeric in [0, 1]")


def build_section_phrases(
    start_tick: int,
    bars: int,
    bar_ticks: int,
    beat_ticks: int,
    degree_count: int,
    energy: float,
    rng: random.Random,
) -> list[PhraseNote]:
    """Build two-bar phrases with setup, development, lift and tonic return."""
    if bars < 1 or bar_ticks < 1 or beat_ticks < 1:
        raise ValueError("bars, bar_ticks and beat_ticks must be positive")
    if degree_count < 3:
        raise ValueError("degree_count must be at least 3")
    if not 0.0 <= energy <= 1.0:
        raise ValueError("energy must be between 0 and 1")

    notes: list[PhraseNote] = []
    beats_per_bar = max(1, round(bar_ticks / beat_ticks))
    total_beats = bars * beats_per_bar
    phrase_beats = beats_per_bar * 2
    high_degree = min(degree_count - 1, max(3, degree_count - 2))
    current = 0

    for beat_index in range(total_beats):
        phrase_pos = beat_index % phrase_beats
        phrase_end = phrase_pos == phrase_beats - 1
        final_beat = beat_index == total_beats - 1

        # Phrase arc: establish, explore, rise, then resolve.
        if final_beat or phrase_end:
            target = 0
        elif phrase_pos == 0:
            target = 0
        elif phrase_pos < phrase_beats * 0.25:
            target = rng.choice([0, 1, 2])
        elif phrase_pos < phrase_beats * 0.65:
            target = rng.choice([2, 3, min(4, degree_count - 1), current])
        elif phrase_pos < phrase_beats - 2:
            target = rng.choice([high_degree, max(1, high_degree - 1), current])
        else:
            target = rng.choice([1, degree_count - 1, 2])

        # Avoid a completely static line without allowing arbitrary octave jumps.
        if phrase_pos not in (0,) and not phrase_end and not final_beat:
            if rng.random() < 0.22:
                target = max(0, min(degree_count - 1, current + rng.choice([-2, -1, 1, 2])))
        current = target

        # Density follows section energy, while phrase anchors are retained.
        anchor = phrase_pos == 0 or phrase_end or final_beat
        if not anchor and rng.random() > (0.48 + energy * 0.42):
            continue

        beat_tick = start_tick + beat_index * beat_ticks
        subdivision = beat_ticks // 2
        use_subdivision = energy >= 0.68 and not anchor and subdivision >= 30 and rng.random() < 0.28
        onset = beat_tick + (subdivision if use_subdivision else 0)
        duration = max(45, int((subdivision if use_subdivision else beat_ticks) * rng.choice([0.58, 0.72, 0.88])))
        octave = 1 if energy >= 0.72 and target >= high_degree and rng.random() < 0.35 else 0
        velocity_factor = min(1.0, max(0.0, 0.58 + energy * 0.34 + rng.uniform(-0.06, 0.06)))
        notes.append(PhraseNote(onset, duration, target, octave, velocity_factor))

    return notes



def phrase_to_performance_events(
    phrase: list[PhraseNote] | tuple[PhraseNote, ...],
    scale: ScaleDefinition,
    root_midi: int,
    *,
    require_production: bool = True,
) -> tuple[PerformanceEvent, ...]:
    """Convert phrase degrees into absolute cents without equal-tempered rounding."""
    if require_production and not scale.production_eligible:
        raise ValueError(f"scale {scale.scale_id!r} is not production eligible")
    if type(root_midi) is not int or not 0 <= root_midi <= 127:
        raise ValueError("root_midi must be an integer in [0, 127]")
    degrees = scale.pitch_class_cents
    events: list[PerformanceEvent] = []
    ordered = tuple(sorted(phrase, key=lambda item: (item.tick, item.degree, item.octave)))
    for index, note in enumerate(ordered):
        if note.degree >= len(degrees):
            raise ValueError(f"phrase degree {note.degree} is outside scale {scale.scale_id!r}")
        pitch_cents = root_midi * 100 + note.octave * 1200 + degrees[note.degree]
        velocity = max(1, min(127, round(note.velocity_factor * 127)))
        duration = note.duration
        if index + 1 < len(ordered):
            gap = ordered[index + 1].tick - note.tick
            if gap <= 0:
                raise ValueError("phrase notes must have strictly increasing onset ticks")
            duration = min(duration, gap)
        events.append(PerformanceEvent(
            event_id=f"melody:{index}:{note.tick}:{note.degree}",
            start_tick=note.tick,
            duration_ticks=duration,
            pitch_cents=round(pitch_cents),
            velocity=velocity,
            technique="normal",
            articulation="sustain",
        ))
    return tuple(events)


def generate_melody_performance_events(
    *,
    start_tick: int,
    bars: int,
    bar_ticks: int,
    beat_ticks: int,
    energy: float,
    scale: ScaleDefinition,
    root_midi: int,
    instrument: InstrumentProfile,
    seed: int,
    require_production: bool = True,
) -> tuple[PerformanceEvent, ...]:
    """Generate a generic contour phrase and validate it against the instrument.

    This is not a maqam sayr, jins-transition, ornament or prosody interpreter.
    """
    if type(seed) is not int:
        raise ValueError("melody seed must be an integer")
    if require_production and not scale.production_eligible:
        raise ValueError(f"scale {scale.scale_id!r} is not production eligible")
    rng = random.Random(seed)
    phrase = build_section_phrases(
        start_tick=start_tick,
        bars=bars,
        bar_ticks=bar_ticks,
        beat_ticks=beat_ticks,
        degree_count=len(scale.pitch_class_cents),
        energy=energy,
        rng=rng,
    )
    events = phrase_to_performance_events(
        phrase, scale, root_midi, require_production=require_production
    )
    return validate_performance(events, instrument)
