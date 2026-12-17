"""Deterministic first-slice arrangement generator."""
from __future__ import annotations

import random
from .brief import MusicalBrief
from .knowledge import get_maqam
from .midi import MidiTrack, write_midi

PPQ = 480


def _bar_ticks(numerator: int, denominator: int) -> int:
    return PPQ * numerator * 4 // denominator


def _scale_pitch(root_midi: int, interval_cents: int, octave: int = 0) -> tuple[int, int]:
    absolute = root_midi * 100 + interval_cents + octave * 1200
    midi_note = round(absolute / 100)
    cents_offset = absolute - midi_note * 100
    return max(0, min(127, midi_note)), cents_offset


def _bend_value(cents_offset: int, bend_range_semitones: int = 2) -> int:
    # MIDI pitch bend is 14-bit, center 8192; range is configured explicitly by RPN.
    return round(8192 + (cents_offset / (bend_range_semitones * 100)) * 8192)


def generate_arrangement(brief: MusicalBrief, output_path: str) -> dict:
    maqam = get_maqam(brief.maqam)
    rng = random.Random(brief.seed)
    bar_ticks = _bar_ticks(brief.numerator, brief.denominator)
    total_bars = sum(s.bars for s in brief.sections)
    tracks: list[MidiTrack] = []
    role_channels = {"melody": 0, "bass": 1, "harmony": 2, "drums": 9}
    role_names = {"melody": "Lead Melody (microtonal pitch bend)", "bass": "Bass", "harmony": "Harmony", "drums": "Drums"}
    scale = maqam.intervals_cents

    for role in brief.roles:
        track = MidiTrack(role_names[role], role_channels[role])
        if role == "melody":
            track.configure_pitch_bend_range(2, 0)
            cursor = 0
            degree = 0
            for section in brief.sections:
                beats_per_bar = brief.numerator
                step = max(60, bar_ticks // beats_per_bar)
                for _bar in range(section.bars):
                    for beat in range(beats_per_bar):
                        if rng.random() > (0.55 + section.energy * 0.35):
                            continue
                        degree += rng.choice([-1, 0, 1, 2])
                        degree = max(0, min(6, degree))
                        interval = scale[degree]
                        octave = 1 if section.energy > 0.65 and rng.random() > 0.65 else 0
                        note, cents = _scale_pitch(brief.root_midi, interval, octave)
                        start = cursor + beat * step
                        duration = max(60, int(step * rng.choice([0.55, 0.75, 0.9])))
                        track.pitch_bend(start, _bend_value(cents))
                        track.note(start, duration, note, int(68 + section.energy * 45))
                        track.pitch_bend(start + duration, 8192)
                cursor += section.bars * bar_ticks
        elif role == "bass":
            cursor = 0
            for section in brief.sections:
                for bar in range(section.bars):
                    root_note, _ = _scale_pitch(brief.root_midi - 12, 0)
                    velocity = int(62 + section.energy * 50)
                    track.note(cursor + bar * bar_ticks, max(60, bar_ticks * 3 // 4), root_note, velocity)
                cursor += section.bars * bar_ticks
        elif role == "harmony":
            cursor = 0
            chord_degrees = (0, 2, 4)
            for section in brief.sections:
                for bar in range(section.bars):
                    start = cursor + bar * bar_ticks
                    for degree in chord_degrees:
                        interval = scale[degree]
                        note, _ = _scale_pitch(brief.root_midi, interval, -1)
                        track.note(start, bar_ticks * 3 // 4, note, int(48 + section.energy * 38))
                cursor += section.bars * bar_ticks
        elif role == "drums":
            cursor = 0
            for section in brief.sections:
                for bar in range(section.bars):
                    base = cursor + bar * bar_ticks
                    # General MIDI percussion: kick 36, snare 38, closed hi-hat 42.
                    beat_ticks = PPQ * 4 // brief.denominator
                    for beat in range(brief.numerator):
                        tick = base + beat * beat_ticks
                        track.note(tick, 60, 36 if beat == 0 else 38 if beat % 2 else 42, int(65 + section.energy * 48))
                        if section.energy > 0.55:
                            track.note(tick + beat_ticks // 2, 45, 42, 55)
                cursor += section.bars * bar_ticks
        tracks.append(track)

    write_midi(output_path, tracks, brief.tempo_bpm, brief.numerator, brief.denominator)
    return {
        "status": "generated",
        "title": brief.title,
        "output": output_path,
        "tempo_bpm": brief.tempo_bpm,
        "meter": f"{brief.numerator}/{brief.denominator}",
        "maqam": maqam.name,
        "total_bars": total_bars,
        "tracks": list(brief.roles),
        "warnings": [
            "Maqam intervals are starter approximations and require expert review.",
            "Microtonal pitch bend is implemented for the monophonic lead track only.",
            "Bass and harmony are a basic scaffold, not a validated professional arrangement.",
        ],
        "engine_version": "0.1.0",
        "seed": brief.seed,
    }
