"""Explicit end-to-end arrangement-plan compiler.

This orchestration layer connects reviewed maqam, sayr, harmony, bass, and
rhythm records into one editable multi-track MIDI file. It deliberately
requires explicit musical decisions; it does not infer chord functions,
bass roots, rhythmic symbol meanings, or melody degrees.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .bass import compile_bass_progression, render_bass, validate_bass_pattern
from .harmony import compile_progression, render_progression
from .harmony_schema import validate_chord_definition, validate_progression_definition
from .maqam_schema import validate_maqam_record
from .midi import MidiTrack, write_midi
from .mpe import MPETrack
from .performance import PerformanceEvent
from .rhythm_schema import validate_rhythm_record

PPQ = 480
REVIEWED = {"reviewed", "approved"}
# Harmony uses lower-zone member channels 2..9; bass uses upper-zone member
# channel 15. Reserve channel 10 for GM drums and channel 14 for melody.
ROLE_CHANNELS = {"melody": 13, "bass": 14, "harmony": 2, "drums": 9}


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _reviewed(record: dict[str, Any], label: str) -> None:
    _require(
        record.get("review_status", "").strip().casefold() in REVIEWED,
        f"{label} is not production-approved",
    )


def _midi_pitch_and_bend(root_midi: int, interval_cents: float, octave: int) -> tuple[int, int]:
    absolute = root_midi * 100 + round(interval_cents) + octave * 1200
    note = round(absolute / 100)
    offset = absolute - note * 100
    _require(0 <= note <= 127, "melody pitch exceeds MIDI note range")
    # The arrangement melody track configures a +/-2 semitone bend range.
    bend = round(8192 + (offset / 200) * 8192)
    _require(0 <= bend <= 16383, "melody pitch bend exceeds configured range")
    return note, bend


def _section_duration_ticks(bars: int, numerator: int, denominator: int) -> int:
    bar_ticks_numerator = PPQ * numerator * 4
    _require(bar_ticks_numerator % denominator == 0, "meter does not resolve to integer MIDI ticks")
    return bars * (bar_ticks_numerator // denominator)


def _generate_sayr_phrase(
    sayr_degrees: list[int],
    cadence_degrees: list[int] | None,
    section_quarters: int,
    energy: float,
) -> list[dict[str, int]]:
    """Create a deterministic starter phrase from an explicitly selected reviewed sayr."""
    _require(len(sayr_degrees) >= 2, "automatic melody requires a sayr with at least two degrees")
    _require(section_quarters >= 1, "automatic melody requires a positive section duration")
    count = min(
        section_quarters,
        max(1, round(section_quarters * (0.5 + 0.5 * energy))),
    )
    endpoint = cadence_degrees[-1] if cadence_degrees else sayr_degrees[-1]
    endpoint_steps = [i for i, degree in enumerate(sayr_degrees) if degree == endpoint]
    _require(bool(endpoint_steps),
             "automatic melody sayr does not contain the selected cadence endpoint")
    endpoint_step = endpoint_steps[-1]
    last_index = len(sayr_degrees) - 1
    events: list[dict[str, int]] = []
    for index in range(count):
        if count == 1:
            step = endpoint_step
        else:
            phase = index / (count - 1)
            contour = 2 * phase if phase <= 0.5 else 2 * (1 - phase)
            step = round(contour * last_index)
            if index == count - 1:
                step = endpoint_step
        start = (index * section_quarters) // count
        end = ((index + 1) * section_quarters) // count
        velocity = min(112, max(55, round(76 + energy * 27 + (7 if index % 4 == 0 else 0))))
        if index == count - 1:
            velocity = min(112, velocity + 3)
        events.append({
            "start_quarters": start,
            "duration_quarters": max(1, end - start),
            "sayr_step": step,
            "velocity": velocity,
            "octave": 0,
        })
    return events


def _validate_provenance(record: dict[str, Any], label: str) -> None:
    sources = record.get("provenance")
    _require(isinstance(sources, list) and bool(sources), f"{label} requires structured provenance")
    for source in sources:
        _require(isinstance(source, dict), f"{label} provenance entries must be objects")
        for field in ("source_id", "title", "locator", "license"):
            _require(
                isinstance(source.get(field), str) and source[field].strip(),
                f"{label} provenance requires {field}",
            )


def _prepare_plan(plan: Any) -> dict[str, Any]:
    _require(isinstance(plan, dict), "arrangement plan must be a JSON object")
    _require(plan.get("schema_version") == "1.0", "unsupported arrangement plan schema_version")
    for field in ("title",):
        _require(isinstance(plan.get(field), str) and plan[field].strip(), f"{field} is required")
    tempo = plan.get("tempo_bpm")
    _require(type(tempo) is int and 30 <= tempo <= 300, "tempo_bpm must be an integer in [30, 300]")
    meter = plan.get("meter")
    _require(isinstance(meter, dict), "meter must be an object")
    numerator, denominator = meter.get("numerator"), meter.get("denominator")
    _require(type(numerator) is int and 1 <= numerator <= 32, "meter.numerator is invalid")
    _require(type(denominator) is int and denominator in {1, 2, 4, 8, 16}, "meter.denominator is invalid")
    root_midi = plan.get("root_midi")
    _require(type(root_midi) is int and 0 <= root_midi <= 127, "root_midi must be in [0, 127]")

    maqam = validate_maqam_record(plan.get("maqam"))
    _reviewed(maqam, "maqam")
    _validate_provenance(maqam, "maqam")
    variant_id = plan.get("tuning_variant_id")
    variants = {item["id"]: item for item in maqam["tuning_variants"]}
    _require(isinstance(variant_id, str) and variant_id in variants, "unknown tuning_variant_id")
    intervals = variants[variant_id]["intervals_cents"]

    harmony_data = plan.get("harmony")
    _require(isinstance(harmony_data, dict), "harmony must be an object")
    chords: dict[str, dict[str, Any]] = {}
    for item in harmony_data.get("chords", []):
        chord = validate_chord_definition(item)
        _reviewed(chord, "harmony chord")
        _validate_provenance(chord, "harmony chord")
        _require(chord["chord_id"] not in chords, f"duplicate chord_id {chord['chord_id']!r}")
        chords[chord["chord_id"]] = chord
    progressions: dict[str, dict[str, Any]] = {}
    for item in harmony_data.get("progressions", []):
        progression = validate_progression_definition(item)
        _reviewed(progression, "harmony progression")
        _validate_provenance(progression, "harmony progression")
        _require(progression["progression_id"] not in progressions,
                 f"duplicate progression_id {progression['progression_id']!r}")
        progressions[progression["progression_id"]] = progression
    _require(bool(chords) and bool(progressions), "harmony requires chords and progressions")

    bass_data = plan.get("bass")
    _require(isinstance(bass_data, dict), "bass must be an object")
    bass_patterns: dict[str, dict[str, Any]] = {}
    for item in bass_data.get("patterns", []):
        pattern = validate_bass_pattern(item)
        _reviewed(pattern, "bass pattern")
        _require(pattern["pattern_id"] not in bass_patterns,
                 f"duplicate bass pattern_id {pattern['pattern_id']!r}")
        bass_patterns[pattern["pattern_id"]] = pattern
    bass_progressions: dict[str, dict[str, Any]] = {}
    for item in bass_data.get("progressions", []):
        _require(isinstance(item, dict), "bass progression must be an object")
        _reviewed(item, "bass progression")
        _validate_provenance(item, "bass progression")
        pid = item.get("progression_id")
        _require(isinstance(pid, str) and pid and pid not in bass_progressions,
                 f"invalid or duplicate bass progression_id {pid!r}")
        bass_progressions[pid] = item
    _require(bool(bass_patterns) and bool(bass_progressions), "bass requires patterns and progressions")

    rhythm = validate_rhythm_record(plan.get("rhythm"))
    _reviewed(rhythm, "rhythm")
    _validate_provenance(rhythm, "rhythm")
    _require(rhythm["meter"] == meter, "rhythm meter does not match arrangement meter")
    drum_map = plan.get("drum_map")
    _require(isinstance(drum_map, dict), "drum_map must explicitly map rhythm sounds to MIDI notes")
    for sound, note in drum_map.items():
        _require(sound in {"dum", "tak", "other"}, f"unsupported drum_map sound {sound!r}")
        _require(type(note) is int and 0 <= note <= 127, f"drum_map[{sound!r}] must be a MIDI note")
    used_sounds = {stroke["sound"] for stroke in rhythm["strokes"] if stroke["sound"] != "rest"}
    _require(used_sounds.issubset(drum_map), "drum_map is missing one or more rhythm sounds")
    default_drum_duration = plan.get("default_drum_duration_ticks")
    _require(type(default_drum_duration) is int and default_drum_duration > 0,
             "default_drum_duration_ticks must be a positive integer")
    variant = plan.get("rhythm_variant")
    if variant is not None:
        _require(variant in rhythm["variant_labels"], "rhythm_variant is not declared by the rhythm record")
    elif any("variant" in stroke for stroke in rhythm["strokes"]):
        raise ValueError("rhythm_variant is required when the source rhythm has variant-specific strokes")

    sections = plan.get("sections")
    _require(isinstance(sections, list) and bool(sections), "sections must be a non-empty array")
    sections = [dict(item) for item in sections]
    section_ids: set[str] = set()
    for index, section in enumerate(sections):
        _require(isinstance(section, dict), f"section {index} must be an object")
        name = section.get("name")
        _require(isinstance(name, str) and name.strip(), f"section {index} requires a name")
        _require(name not in section_ids, f"duplicate section name {name!r}")
        section_ids.add(name)
        bars = section.get("bars")
        _require(type(bars) is int and bars > 0, f"section {name!r} bars must be positive")
        energy = section.get("energy")
        _require(type(energy) in (int, float) and 0 <= energy <= 1,
                 f"section {name!r} energy must be in [0, 1]")
        h_id, h_root = section.get("harmony_progression_id"), section.get("harmony_root_midi")
        _require(h_id in progressions, f"section {name!r} references unknown harmony progression")
        _require(type(h_root) is int and 0 <= h_root <= 127,
                 f"section {name!r} requires explicit harmony_root_midi")
        b_id = section.get("bass_progression_id")
        _require(b_id in bass_progressions, f"section {name!r} references unknown bass progression")
        melody = section.get("melody")
        _require(isinstance(melody, dict), f"section {name!r} requires a melody object")
        melody = dict(melody)
        section["melody"] = melody
        sayr_id = melody.get("sayr_id")
        sayr_degrees = None
        if sayr_id is not None:
            pathways = {item["id"]: item for item in maqam["sayr"]}
            _require(sayr_id in pathways, f"section {name!r} references unknown sayr_id")
            sayr_degrees = pathways[sayr_id]["degrees"]
        cadence_id = melody.get("cadence_id")
        cadence_degrees = None
        if cadence_id is not None:
            cadences = {item["id"]: item for item in maqam["cadences"]}
            _require(cadence_id in cadences, f"section {name!r} references unknown cadence_id")
            cadence_degrees = cadences[cadence_id]["degrees"]
        duration_ticks = _section_duration_ticks(bars, numerator, denominator)
        _require(duration_ticks % PPQ == 0,
                 f"section {name!r} duration must resolve to whole quarter notes for current progression contracts")
        section_quarters = duration_ticks // PPQ
        if melody.get("auto_generate") is True:
            _require(not melody.get("events"),
                     f"section {name!r} cannot combine auto_generate with explicit melody events")
            _require(sayr_degrees is not None,
                     f"section {name!r} automatic melody requires a reviewed sayr_id")
            melody["events"] = _generate_sayr_phrase(
                sayr_degrees, cadence_degrees, section_quarters, float(energy)
            )
            melody["generation_mode"] = "deterministic_sayr_starter"
        else:
            _require(isinstance(melody.get("events"), list) and bool(melody["events"]),
                     f"section {name!r} requires explicit melody events or auto_generate=true")
        for progression in (progressions[h_id],):
            total = sum(step["duration_quarters"] for step in progression["steps"])
            _require(total == section_quarters,
                     f"section {name!r} harmony progression duration ({total} quarters) does not fill section ({section_quarters})")
        bass_progression = bass_progressions[b_id]
        steps = bass_progression.get("steps")
        _require(isinstance(steps, list) and bool(steps), f"bass progression {b_id!r} requires steps")
        bass_total = 0
        for step in steps:
            _require(isinstance(step, dict), "bass progression steps must be objects")
            _require(type(step.get("duration_quarters")) is int and step["duration_quarters"] > 0,
                     "bass progression duration_quarters must be positive")
            bass_total += step["duration_quarters"]
        _require(bass_total == section_quarters,
                 f"section {name!r} bass progression duration ({bass_total} quarters) does not fill section ({section_quarters})")
        last_end = 0
        resolved_degrees = []
        for event in melody["events"]:
            _require(isinstance(event, dict), "melody events must be objects")
            start, duration, octave, velocity = (
                event.get("start_quarters"), event.get("duration_quarters"),
                event.get("octave", 0), event.get("velocity", 88),
            )
            _require(type(start) is int and start >= 0, "melody start_quarters must be non-negative")
            _require(type(duration) is int and duration > 0, "melody duration_quarters must be positive")
            _require(type(octave) is int and -3 <= octave <= 3, "melody octave must be in [-3, 3]")
            _require(type(velocity) is int and 1 <= velocity <= 127, "melody velocity must be in [1, 127]")
            _require(start >= last_end, f"section {name!r} melody must be monophonic and time-ordered")
            _require(start + duration <= section_quarters,
                     f"section {name!r} melody event exceeds section duration")
            if sayr_degrees is not None:
                step_index = event.get("sayr_step")
                _require(type(step_index) is int and 0 <= step_index < len(sayr_degrees),
                         f"section {name!r} melody event requires a valid sayr_step")
                degree = sayr_degrees[step_index]
                _require("degree" not in event, "use sayr_step, not degree, when a sayr_id is selected")
            else:
                degree = event.get("degree")
                _require(type(degree) is int, "melody event requires explicit degree or selected sayr_step")
            _require(0 <= degree < len(intervals), "melody degree is outside selected tuning variant")
            resolved_degrees.append(degree)
            last_end = start + duration
        if cadence_degrees is not None:
            _require(bool(resolved_degrees) and resolved_degrees[-1] == cadence_degrees[-1],
                     f"section {name!r} final melody degree does not match selected cadence endpoint")
        jins_segments = melody.get("jins_segments", [])
        _require(isinstance(jins_segments, list), f"section {name!r} jins_segments must be an array")
        jins_by_id = {item["id"]: item for item in maqam["ajnas"]}
        for segment in jins_segments:
            _require(isinstance(segment, dict), "jins segment must be an object")
            jins_id = segment.get("jins_id")
            start_event, end_event = segment.get("start_event"), segment.get("end_event")
            _require(jins_id in jins_by_id, f"section {name!r} references unknown jins_id")
            _require(type(start_event) is int and type(end_event) is int
                     and 0 <= start_event < end_event <= len(resolved_degrees),
                     "jins segment must use a valid half-open event index range")
            allowed_degrees = set(jins_by_id[jins_id]["degrees"])
            _require(all(degree in allowed_degrees
                         for degree in resolved_degrees[start_event:end_event]),
                     f"section {name!r} melody leaves selected jins {jins_id!r} degree set")
        ghammaz_event_index = melody.get("ghammaz_event_index")
        if ghammaz_event_index is not None:
            _require(type(maqam["ghammaz_degree"]) is int,
                     "maqam has no reviewed ghammaz_degree to bind")
            _require(type(ghammaz_event_index) is int
                     and 0 <= ghammaz_event_index < len(resolved_degrees),
                     "ghammaz_event_index is out of range")
            _require(resolved_degrees[ghammaz_event_index] == maqam["ghammaz_degree"],
                     f"section {name!r} selected ghammaz event does not use the maqam ghammaz degree")

    return {
        "tempo_bpm": tempo, "meter": meter, "root_midi": root_midi,
        "maqam": maqam, "tuning_variant_id": variant_id, "intervals_cents": intervals,
        "chords": chords, "harmony_progressions": progressions,
        "bass_patterns": bass_patterns, "bass_progressions": bass_progressions,
        "rhythm": rhythm, "drum_map": drum_map,
        "default_drum_duration_ticks": default_drum_duration,
        "rhythm_variant": variant, "sections": sections, "title": plan["title"],
    }


def compile_arrangement_plan(plan: Any, output_path: str | Path) -> dict[str, Any]:
    """Compile a complete reviewed plan into four editable MIDI role tracks."""
    data = _prepare_plan(plan)
    numerator, denominator = data["meter"]["numerator"], data["meter"]["denominator"]
    bar_ticks = _section_duration_ticks(1, numerator, denominator)
    beat_ticks = PPQ * 4 // denominator
    _require(beat_ticks % data["rhythm"]["subdivisions_per_beat"] == 0,
             "rhythm subdivisions_per_beat must divide the meter beat tick length")
    subdivision_ticks = beat_ticks // data["rhythm"]["subdivisions_per_beat"]

    melody_track = MidiTrack("Melody — reviewed maqam tuning", ROLE_CHANNELS["melody"])
    melody_track.configure_pitch_bend_range(2, 0)
    bass_track = MPETrack(
        "Bass — MPE upper-zone channel-per-note",
        member_channels=(14,),
        master_channel=15,
        pitch_bend_range_cents=200,
    )
    bass_performance_events: list[PerformanceEvent] = []
    harmony_track = MPETrack(
        "Harmony — MPE channel-per-note",
        member_channels=tuple(range(1, 9)),
        pitch_bend_range_cents=200,
    )
    harmony_performance_events: list[PerformanceEvent] = []
    drums_track = MidiTrack("Drums — reviewed rhythmic cycle", ROLE_CHANNELS["drums"])

    cursor = 0
    for section in data["sections"]:
        bars = section["bars"]
        section_ticks = bars * bar_ticks
        h_progression = data["harmony_progressions"][section["harmony_progression_id"]]
        compiled_harmony = compile_progression(
            h_progression, data["chords"], root_midi=section["harmony_root_midi"],
            start_tick=cursor, ppq=PPQ,
        )
        _require(compiled_harmony.duration_ticks == section_ticks,
                 f"section {section['name']!r} harmony events do not fill its exact tick length")
        harmony_performance_events.extend(
            PerformanceEvent(
                event_id=(
                    f"{compiled_harmony.progression_id}:{event.chord_id}:"
                    f"{event.voice_index}:{event.start_tick}"
                ),
                start_tick=event.start_tick,
                duration_ticks=event.duration_ticks,
                pitch_cents=event.pitch_cents,
                velocity=event.velocity,
                technique="normal",
                articulation="sustain",
            )
            for event in compiled_harmony.events
        )

        b_progression = data["bass_progressions"][section["bass_progression_id"]]
        compiled_bass = compile_bass_progression(
            b_progression, data["bass_patterns"], start_tick=cursor, ppq=PPQ,
        )
        _require(compiled_bass.duration_ticks == section_ticks,
                 f"section {section['name']!r} bass events do not fill its exact tick length")
        bass_performance_events.extend(
            PerformanceEvent(
                event_id=(
                    f"{compiled_bass.progression_id}:{event.pattern_id}:"
                    f"{event.start_tick}:{event.pitch_cents}"
                ),
                start_tick=event.start_tick,
                duration_ticks=event.duration_ticks,
                pitch_cents=event.pitch_cents,
                velocity=event.velocity,
                technique="normal",
                articulation="sustain",
            )
            for event in compiled_bass.events
        )

        melody = section["melody"]
        sayr_path = None
        if melody.get("sayr_id") is not None:
            sayr_path = next(item for item in data["maqam"]["sayr"]
                             if item["id"] == melody["sayr_id"])["degrees"]
        for event in melody["events"]:
            degree = sayr_path[event["sayr_step"]] if sayr_path is not None else event["degree"]
            note, bend = _midi_pitch_and_bend(
                data["root_midi"], data["intervals_cents"][degree], event.get("octave", 0),
            )
            start = cursor + event["start_quarters"] * PPQ
            duration = event["duration_quarters"] * PPQ
            melody_track.pitch_bend(start, bend)
            melody_track.note(start, duration, note, event.get("velocity", 88))
            melody_track.pitch_bend(start + duration, 8192)

        rhythm = data["rhythm"]
        variant = data["rhythm_variant"]
        cycle_length = numerator * rhythm["subdivisions_per_beat"]
        for bar in range(bars):
            bar_start = cursor + bar * bar_ticks
            for stroke in rhythm["strokes"]:
                if stroke["sound"] == "rest":
                    continue
                if "variant" in stroke and stroke["variant"] != variant:
                    continue
                tick = bar_start + stroke["position"] * subdivision_ticks
                duration = stroke.get("duration_ticks", data["default_drum_duration_ticks"])
                _require(stroke["position"] < cycle_length,
                         "rhythm stroke position exceeds the selected cycle")
                _require(stroke["position"] * subdivision_ticks + duration <= bar_ticks,
                         "rhythm stroke duration crosses the bar boundary")
                note = data["drum_map"][stroke["sound"]]
                accent_factor = {"weak": 0.78, "medium": 0.9, "strong": 1.0}[stroke["accent"]]
                velocity = stroke.get("velocity", round(90 * accent_factor * (0.65 + section["energy"] * 0.35)))
                drums_track.note(tick, duration, note, velocity)
        cursor += section_ticks

    harmony_track.render_events(harmony_performance_events)
    bass_track.render_events(bass_performance_events)
    tracks = [melody_track, bass_track, harmony_track, drums_track]
    write_midi(output_path, tracks, data["tempo_bpm"], numerator, denominator)
    return {
        "status": "generated",
        "title": data["title"],
        "output": str(output_path),
        "tempo_bpm": data["tempo_bpm"],
        "meter": f"{numerator}/{denominator}",
        "maqam_id": data["maqam"]["maqam_id"],
        "tuning_variant_id": data["tuning_variant_id"],
        "sections": [{"name": item["name"], "bars": item["bars"]} for item in data["sections"]],
        "total_bars": sum(item["bars"] for item in data["sections"]),
        "tracks": ["melody", "bass", "harmony", "drums"],
        "melody_generation": {
            item["name"]: item["melody"].get("generation_mode", "explicit")
            for item in data["sections"]
        },
        "knowledge_status": "all embedded records passed explicit production review gates",
        "warnings": [
            "Review-status and provenance fields passed schema gates; this is not independent proof of legal rights or musical authenticity.",
            "Harmony and bass roots remain explicit; automatic melody mode follows the supplied sayr/cadence and is a starter phrase, not expert composition.",
            "Drum sound-to-MIDI mapping is explicitly supplied by the arrangement plan.",
            "Harmony uses an 8-channel MPE lower zone and bass uses a 1-channel MPE upper zone for per-note microtonal pitch.",
            "This MIDI file has not been auditioned in an external DAW.",
        ],
    }


def render_arrangement_file(input_path: str | Path, output_path: str | Path) -> dict[str, Any]:
    """Load a JSON arrangement plan and render its MIDI output."""
    with Path(input_path).open("r", encoding="utf-8") as handle:
        plan = json.load(handle)
    return compile_arrangement_plan(plan, output_path)
