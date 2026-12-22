"""Instrument playability, performance events and deterministic humanization.

Instrument capabilities are supplied explicitly by a reviewed/user-authored profile.
This module does not guess instrument ranges, techniques or acoustic behavior.
"""
from __future__ import annotations

from dataclasses import dataclass
import random
from typing import Iterable


@dataclass(frozen=True)
class InstrumentProfile:
    instrument_id: str
    min_pitch_cents: int
    max_pitch_cents: int
    max_polyphony: int
    techniques: frozenset[str]
    supports_microtonal: bool = False
    pitch_bend_range_cents: int = 0

    def __post_init__(self) -> None:
        if not isinstance(self.instrument_id, str) or not self.instrument_id.strip():
            raise ValueError("instrument_id is required")
        if (
            type(self.min_pitch_cents) is not int
            or type(self.max_pitch_cents) is not int
            or not 0 <= self.min_pitch_cents < self.max_pitch_cents <= 12700
        ):
            raise ValueError("instrument pitch range must be integer, ordered, and within MIDI cents range")
        if type(self.max_polyphony) is not int or self.max_polyphony < 1:
            raise ValueError("max_polyphony must be a positive integer")
        if not isinstance(self.techniques, (set, frozenset, tuple, list)) or any(
            not isinstance(item, str) or not item.strip() for item in self.techniques
        ):
            raise ValueError("instrument techniques must be non-empty strings")
        object.__setattr__(self, "techniques", frozenset(self.techniques))
        if type(self.supports_microtonal) is not bool:
            raise ValueError("supports_microtonal must be a boolean")
        if type(self.pitch_bend_range_cents) is not int or self.pitch_bend_range_cents < 0:
            raise ValueError("pitch_bend_range_cents must be a non-negative integer")
        if self.supports_microtonal and self.pitch_bend_range_cents <= 0:
            raise ValueError("microtonal instruments require an explicit positive pitch-bend range")


@dataclass(frozen=True)
class PerformanceEvent:
    event_id: str
    start_tick: int
    duration_ticks: int
    pitch_cents: int
    velocity: int
    technique: str = "normal"
    articulation: str = "sustain"
    locked: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.event_id, str) or not self.event_id.strip():
            raise ValueError("performance event_id is required")
        if type(self.start_tick) is not int or self.start_tick < 0:
            raise ValueError("start_tick must be a non-negative integer")
        if type(self.duration_ticks) is not int or self.duration_ticks <= 0:
            raise ValueError("duration_ticks must be a positive integer")
        if type(self.pitch_cents) is not int or not 0 <= self.pitch_cents <= 12700:
            raise ValueError("pitch_cents must be an integer in [0, 12700]")
        if type(self.velocity) is not int or not 1 <= self.velocity <= 127:
            raise ValueError("velocity must be an integer in [1, 127]")
        if (
            not isinstance(self.technique, str) or not self.technique.strip()
            or not isinstance(self.articulation, str) or not self.articulation.strip()
        ):
            raise ValueError("technique and articulation are required non-empty strings")
        if type(self.locked) is not bool:
            raise ValueError("locked must be a boolean")


@dataclass(frozen=True)
class HumanizationProfile:
    timing_jitter_ticks: int = 0
    velocity_jitter: int = 0
    duration_variation: float = 0.0

    def __post_init__(self) -> None:
        if type(self.timing_jitter_ticks) is not int or self.timing_jitter_ticks < 0:
            raise ValueError("timing_jitter_ticks must be a non-negative integer")
        if type(self.velocity_jitter) is not int or not 0 <= self.velocity_jitter <= 126:
            raise ValueError("velocity_jitter must be an integer in [0, 126]")
        if isinstance(self.duration_variation, bool) or not isinstance(self.duration_variation, (int, float)):
            raise ValueError("duration_variation must be numeric")
        if not 0.0 <= self.duration_variation <= 0.5:
            raise ValueError("duration_variation must be in [0, 0.5]")


def validate_performance(
    events: Iterable[PerformanceEvent],
    instrument: InstrumentProfile,
) -> tuple[PerformanceEvent, ...]:
    """Validate pitch, technique, microtonal and polyphony constraints."""
    ordered = tuple(sorted(events, key=lambda item: (item.start_tick, item.event_id)))
    ids = [event.event_id for event in ordered]
    if len(set(ids)) != len(ids):
        raise ValueError("performance event IDs must be unique")
    active: list[tuple[int, PerformanceEvent]] = []
    for event in ordered:
        if not instrument.min_pitch_cents <= event.pitch_cents <= instrument.max_pitch_cents:
            raise ValueError(f"event {event.event_id!r} is outside instrument pitch range")
        if event.technique not in instrument.techniques:
            raise ValueError(f"instrument does not support technique {event.technique!r}")
        if event.pitch_cents % 100:
            if not instrument.supports_microtonal:
                raise ValueError(f"event {event.event_id!r} is microtonal but instrument profile does not support it")
            nearest = round(event.pitch_cents / 100) * 100
            if abs(event.pitch_cents - nearest) > instrument.pitch_bend_range_cents:
                raise ValueError(f"event {event.event_id!r} exceeds instrument pitch-bend range")
        active = [(end, item) for end, item in active if end > event.start_tick]
        active.append((event.start_tick + event.duration_ticks, event))
        if len(active) > instrument.max_polyphony:
            raise ValueError(
                f"instrument polyphony exceeded at tick {event.start_tick}: "
                f"{len(active)} active notes > {instrument.max_polyphony}"
            )
    return ordered


def humanize_performance(
    events: Iterable[PerformanceEvent],
    profile: HumanizationProfile,
    *,
    seed: int,
    instrument: InstrumentProfile,
) -> tuple[PerformanceEvent, ...]:
    """Apply bounded, repeatable timing/velocity/duration variation.

    Locked events are copied byte-for-byte. The resulting event set is revalidated
    against the instrument profile; invalid humanization is rejected.
    """
    if type(seed) is not int:
        raise ValueError("humanization seed must be an integer")
    rng = random.Random(seed)
    result: list[PerformanceEvent] = []
    for event in events:
        if event.locked:
            result.append(event)
            continue
        shift = rng.randint(-profile.timing_jitter_ticks, profile.timing_jitter_ticks)
        duration_factor = 1.0 + rng.uniform(-profile.duration_variation, profile.duration_variation)
        velocity_shift = rng.randint(-profile.velocity_jitter, profile.velocity_jitter)
        result.append(PerformanceEvent(
            event_id=event.event_id,
            start_tick=max(0, event.start_tick + shift),
            duration_ticks=max(1, round(event.duration_ticks * duration_factor)),
            pitch_cents=event.pitch_cents,
            velocity=max(1, min(127, event.velocity + velocity_shift)),
            technique=event.technique,
            articulation=event.articulation,
            locked=False,
        ))
    return validate_performance(result, instrument)
