"""Deterministic phrase builder using generic contour grammar.

This is intentionally not a maqam sayr interpreter. It creates coherent,
repeatable phrase shapes from supplied scale degrees until reviewed maqam
records provide source-backed sayr and cadence material.
"""
from __future__ import annotations

from dataclasses import dataclass
import random


@dataclass(frozen=True)
class PhraseNote:
    tick: int
    duration: int
    degree: int
    octave: int
    velocity_factor: float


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
