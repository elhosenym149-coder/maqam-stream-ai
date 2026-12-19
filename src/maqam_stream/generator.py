"""Deterministic first-slice arrangement generator."""
from __future__ import annotations

import random
from .brief import MusicalBrief
from .knowledge_index import KnowledgeIndex
from .knowledge_resolver import resolve_maqam
from .melody import build_section_phrases
from .midi import MidiTrack, write_midi
from .rhythm import build_bar_hits

PPQ = 480


def _bar_ticks(numerator: int, denominator: int) -> int:
    return PPQ * numerator * 4 // denominator


def _scale_pitch(root_midi: int, interval_cents: int, octave: int = 0) -> tuple[int, int]:
    absolute = root_midi * 100 + interval_cents + octave * 1200
    midi_note = round(absolute / 100)
    cents_offset = absolute - midi_note * 100
    return max(0, min(127, midi_note)), cents_offset


def _bend_value(cents_offset: int, bend_range_semitones: int = 2) -> int:
    return round(8192 + (cents_offset / (bend_range_semitones * 100)) * 8192)


def generate_arrangement(brief: MusicalBrief, output_path: str, knowledge_index: KnowledgeIndex | None = None) -> dict:
    maqam_resolution = resolve_maqam(brief.maqam, knowledge_index)
    maqam = maqam_resolution.definition
    style_profiles_used = []
    style_warnings = []
    if knowledge_index is not None:
        for style_id in brief.style:
            graph = knowledge_index.resolve_genre_profile(style_id)
            if graph.genre.status != "found" or graph.genre.record is None:
                style_warnings.extend(
                    f"Style profile {style_id!r} not used: {warning}"
                    for warning in graph.genre.warnings
                )
                continue
            profile = graph.genre.record.normalized_fields or {}
            tempo_min = profile.get("tempo_min_bpm")
            tempo_max = profile.get("tempo_max_bpm")
            if isinstance(tempo_min, (int, float)) and brief.tempo_bpm < tempo_min:
                style_warnings.append(f"Tempo {brief.tempo_bpm} is below style {style_id!r} minimum {tempo_min} BPM.")
            if isinstance(tempo_max, (int, float)) and brief.tempo_bpm > tempo_max:
                style_warnings.append(f"Tempo {brief.tempo_bpm} is above style {style_id!r} maximum {tempo_max} BPM.")
            meters = profile.get("meters") or []
            requested_meter = f"{brief.numerator}/{brief.denominator}"
            if meters and requested_meter not in meters:
                style_warnings.append(f"Meter {requested_meter} is not listed in style {style_id!r} source profile.")
            style_profiles_used.append({
                "style_id": style_id,
                "knowledge_id": graph.genre.record.knowledge_id,
            })
            style_warnings.extend(graph.warnings)
    rng = random.Random(brief.seed)
    bar_ticks = _bar_ticks(brief.numerator, brief.denominator)
    beat_ticks = PPQ * 4 // brief.denominator
    total_bars = sum(s.bars for s in brief.sections)
    tracks: list[MidiTrack] = []
    role_channels = {"melody": 0, "bass": 1, "harmony": 2, "drums": 9}
    role_names = {"melody": "Lead Melody (phrase contour + pitch bend)", "bass": "Bass", "harmony": "Harmony", "drums": "Drums"}
    scale = maqam.intervals_cents

    for role in brief.roles:
        track = MidiTrack(role_names[role], role_channels[role])
        if role == "melody":
            track.configure_pitch_bend_range(2, 0)
            cursor = 0
            for section in brief.sections:
                phrase_notes = build_section_phrases(
                    start_tick=cursor,
                    bars=section.bars,
                    bar_ticks=bar_ticks,
                    beat_ticks=beat_ticks,
                    degree_count=len(scale),
                    energy=section.energy,
                    rng=rng,
                )
                for event in phrase_notes:
                    interval = scale[event.degree]
                    note, cents = _scale_pitch(brief.root_midi, interval, event.octave)
                    velocity = int(127 * event.velocity_factor)
                    track.pitch_bend(event.tick, _bend_value(cents))
                    track.note(event.tick, event.duration, note, velocity)
                    track.pitch_bend(event.tick + event.duration, 8192)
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
                        if degree >= len(scale):
                            continue
                        interval = scale[degree]
                        note, _ = _scale_pitch(brief.root_midi, interval, -1)
                        track.note(start, bar_ticks * 3 // 4, note, int(48 + section.energy * 38))
                cursor += section.bars * bar_ticks
        elif role == "drums":
            cursor = 0
            for section in brief.sections:
                for bar in range(section.bars):
                    base = cursor + bar * bar_ticks
                    for hit in build_bar_hits(base, brief.numerator, brief.denominator, section.energy, ppq=PPQ):
                        track.note(hit.tick, hit.duration, hit.note, hit.velocity)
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
        "maqam_source": maqam_resolution.source,
        "maqam_knowledge_id": maqam_resolution.source_knowledge_id,
        "style_profiles_used": style_profiles_used,
        "total_bars": total_bars,
        "tracks": list(brief.roles),
        "warnings": [
            *maqam_resolution.warnings,
            *style_warnings,
            *(
                ["Maqam intervals are starter approximations and require expert review."]
                if maqam_resolution.source == "starter_seed"
                else ["Source maqam intervals passed review/provenance and cents validation; ajnas/sayr semantics remain separately reviewable."]
            ),
            "Melody uses generic phrase contour grammar, not source-backed maqam sayr or cadence rules.",
            "Microtonal pitch bend is implemented for the monophonic lead track only.",
            "Bass and harmony are a basic scaffold, not a validated professional arrangement.",
            "Drums use a generic meter-aware starter groove, not a named or expert-validated iqa' pattern.",
        ],
        "engine_version": "0.3.0",
        "seed": brief.seed,
    }
