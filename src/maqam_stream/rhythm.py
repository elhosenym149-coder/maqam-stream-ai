"""Meter-aware first rhythm engine.

This is an explicit starter groove, not a claim to encode named regional iqa'at.
All positions are generated in the meter's denominator-note unit, so 3/8, 5/8,
6/8, 7/8 and other supported signatures do not assume a quarter-note beat.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DrumHit:
    tick: int
    note: int
    velocity: int
    duration: int = 60


def build_bar_hits(
    bar_start_tick: int,
    numerator: int,
    denominator: int,
    energy: float,
    *,
    ppq: int = 480,
) -> tuple[DrumHit, ...]:
    """Build a conservative kick/snare/hat pattern for one bar.

    GM notes: kick 36, acoustic snare 38, closed hi-hat 42.
    Energy controls velocity and whether offbeat hats are added.
    """
    if not 1 <= numerator <= 32:
        raise ValueError("numerator must be between 1 and 32")
    if denominator not in {1, 2, 4, 8, 16}:
        raise ValueError("unsupported meter denominator")
    if not 0.0 <= energy <= 1.0:
        raise ValueError("energy must be between 0 and 1")
    if ppq <= 0:
        raise ValueError("ppq must be positive")

    beat_ticks = ppq * 4 // denominator
    if beat_ticks < 2:
        raise ValueError("PPQ is too low for this meter denominator")

    hits: list[DrumHit] = []
    base_velocity = round(58 + energy * 42)

    # Primary pulse and a single backbeat anchor; the pattern remains meter-aware.
    hits.append(DrumHit(bar_start_tick, 36, min(127, base_velocity + 8)))
    if numerator >= 3:
        backbeat = numerator // 2
        hits.append(DrumHit(bar_start_tick + backbeat * beat_ticks, 38, base_velocity))

    for beat in range(numerator):
        tick = bar_start_tick + beat * beat_ticks
        hits.append(DrumHit(tick, 42, max(1, base_velocity - 12), 45))
        if energy >= 0.6:
            hits.append(DrumHit(tick + beat_ticks // 2, 42, max(1, base_velocity - 24), 45))

    return tuple(sorted(hits, key=lambda hit: (hit.tick, hit.note)))
