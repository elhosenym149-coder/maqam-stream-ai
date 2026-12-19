"""Explicit master-clock adaptation helpers from architecture v0.2.

All conversions require source values and expose exact rational timing. No
half/double-time, swing, grid quantization or key shift is guessed silently.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import math


@dataclass(frozen=True)
class TempoRange:
    minimum_bpm: float
    maximum_bpm: float

    def __post_init__(self) -> None:
        for value in (self.minimum_bpm, self.maximum_bpm):
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError("tempo range bounds must be finite numbers")
        if self.minimum_bpm <= 0 or self.maximum_bpm < self.minimum_bpm:
            raise ValueError("tempo range must be positive and ordered")


@dataclass(frozen=True)
class TempoAdaptation:
    master_bpm: float
    native_bpm: float
    time_scale: float
    mode: str


def adapt_pattern_tempo(
    master_bpm: float,
    native_bpm: float,
    native_range: TempoRange,
) -> TempoAdaptation:
    """Map a pattern's explicit native BPM to the master BPM at 1x, 1/2x or 2x."""
    for name, value in (("master_bpm", master_bpm), ("native_bpm", native_bpm)):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be a finite positive number")
    if not native_range.minimum_bpm <= native_bpm <= native_range.maximum_bpm:
        raise ValueError("native_bpm is outside the source pattern's declared tempo range")
    ratio = float(native_bpm) / float(master_bpm)
    options = ((1.0, "normal"), (2.0, "half_time"), (0.5, "double_time"))
    for allowed, mode in options:
        if math.isclose(ratio, allowed, rel_tol=0.0, abs_tol=1e-9):
            return TempoAdaptation(float(master_bpm), float(native_bpm), allowed, mode)
    raise ValueError(
        f"native/master tempo ratio {ratio:.6g} is not an explicit 1x, half-time or double-time relation"
    )


def translate_grid_position(
    position: int,
    source_steps_per_bar: int,
    target_steps_per_bar: int,
) -> Fraction:
    """Return exact target-grid units without quantizing fractional positions."""
    if type(position) is not int or type(source_steps_per_bar) is not int or type(target_steps_per_bar) is not int:
        raise ValueError("grid position and grid sizes must be integers")
    if source_steps_per_bar <= 0 or target_steps_per_bar <= 0:
        raise ValueError("grid sizes must be positive")
    if not 0 <= position < source_steps_per_bar:
        raise ValueError("grid position is outside its source bar")
    return Fraction(position * target_steps_per_bar, source_steps_per_bar)


def grid_position_to_tick(
    position: Fraction,
    bar_ticks: int,
    *,
    rounding: str = "exact",
) -> int:
    """Convert an exact bar fraction to ticks with an explicit rounding policy."""
    if type(bar_ticks) is not int or bar_ticks <= 0:
        raise ValueError("bar_ticks must be a positive integer")
    if not isinstance(position, Fraction) or not 0 <= position < 1:
        raise ValueError("position must be a Fraction within [0, 1)")
    tick = position * bar_ticks
    if tick.denominator == 1:
        return tick.numerator
    if rounding == "exact":
        raise ValueError("grid position is not exactly representable at this PPQ/bar length")
    quotient, remainder = divmod(tick.numerator, tick.denominator)
    if rounding == "floor":
        return quotient
    if rounding == "ceil":
        return quotient + 1
    if rounding == "nearest":
        return quotient + (1 if 2 * remainder >= tick.denominator else 0)
    raise ValueError("rounding must be exact, floor, nearest or ceil")


def resolve_swing_ratio(
    master_swing: float,
    *,
    drums_swing: float | None = None,
    user_lock: float | None = None,
) -> float:
    """User lock wins; otherwise drums own the shared swing; then master default."""
    for name, value in (("master_swing", master_swing), ("drums_swing", drums_swing), ("user_lock", user_lock)):
        if value is not None and (
            isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(value) or not 0.0 <= value <= 1.0
        ):
            raise ValueError(f"{name} must be numeric in [0, 1]")
    return float(user_lock if user_lock is not None else drums_swing if drums_swing is not None else master_swing)


def transpose_pitch_cents(
    pitch_cents: int,
    *,
    source_tonic_midi: int,
    master_tonic_midi: int,
) -> int:
    """Transpose absolute pitch by an explicit equal-tempered tonic delta."""
    for name, value in (
        ("pitch_cents", pitch_cents),
        ("source_tonic_midi", source_tonic_midi),
        ("master_tonic_midi", master_tonic_midi),
    ):
        if type(value) is not int:
            raise ValueError(f"{name} must be an integer")
    if not 0 <= pitch_cents <= 12700:
        raise ValueError("pitch_cents must be in MIDI range")
    if not 0 <= source_tonic_midi <= 127 or not 0 <= master_tonic_midi <= 127:
        raise ValueError("tonic MIDI notes must be in [0, 127]")
    result = pitch_cents + (master_tonic_midi - source_tonic_midi) * 100
    if not 0 <= result <= 12700:
        raise ValueError("transposed pitch exceeds MIDI range")
    return result
