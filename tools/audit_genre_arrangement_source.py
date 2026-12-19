#!/usr/bin/env python3
"""Read-only audit of genre-card form, arrangement, and role fields."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import Any

from maqam_stream.knowledge_import import load_knowledge_directory


def count_list(value: Any) -> int:
    return len(value) if isinstance(value, list) else 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_root", type=Path)
    args = parser.parse_args()
    report = load_knowledge_directory(args.source_root)
    cards = [
        item for item in report.records
        if isinstance(item.payload, dict)
        and Path(item.source_path).name.casefold() != "genre-card.template.yaml"
        and isinstance(item.payload.get("names"), dict)
        and isinstance(item.payload.get("taxonomy"), dict)
    ]
    if not cards:
        raise SystemExit(f"No genre-style cards found below {args.source_root}")

    fields: Counter[str] = Counter()
    tempo_ranges: Counter[str] = Counter()
    meters: Counter[str] = Counter()
    form_sections: Counter[int] = Counter()
    form_bar_counts: Counter[int] = Counter()
    density_curve_counts: Counter[int] = Counter()
    section_key_mismatches: list[str] = []
    arrangement_rule_counts: Counter[int] = Counter()
    instrument_counts: Counter[int] = Counter()
    conditional_counts: Counter[int] = Counter()
    rhythm_ref_counts: Counter[int] = Counter()
    maqam_ref_counts: Counter[int] = Counter()
    progression_ref_counts: Counter[int] = Counter()
    chord_ref_counts: Counter[int] = Counter()
    todo_count = verify_count = notes_count = 0
    arrangement_examples: list[str] = []
    invalid_tempo_records: list[str] = []

    for item in cards:
        payload = item.payload
        fields.update(payload.keys())
        tempo = payload.get("tempo") if isinstance(payload.get("tempo"), dict) else {}
        bpm = tempo.get("bpm") if isinstance(tempo.get("bpm"), dict) else {}
        if bpm:
            tempo_ranges[str((bpm.get("min"), bpm.get("max"), bpm.get("typical")))] += 1
            minimum, maximum, typical = bpm.get("min"), bpm.get("max"), bpm.get("typical")
            if not all(isinstance(value, (int, float)) and value > 0 for value in (minimum, maximum, typical)) or not minimum <= typical <= maximum:
                invalid_tempo_records.append(f"{item.stable_id or item.index}: {bpm!r}")
        meter = payload.get("meter")
        if isinstance(meter, list):
            meters.update(str(value) for value in meter)
        form = payload.get("form") if isinstance(payload.get("form"), dict) else {}
        arrangement = payload.get("arrangement") if isinstance(payload.get("arrangement"), dict) else {}
        melody = payload.get("melody") if isinstance(payload.get("melody"), dict) else {}
        harmony = payload.get("harmony") if isinstance(payload.get("harmony"), dict) else {}
        form_sections[count_list(form.get("sections"))] += 1
        bars = form.get("bars") if isinstance(form.get("bars"), dict) else {}
        density_curve = arrangement.get("density_curve") if isinstance(arrangement.get("density_curve"), dict) else {}
        form_bar_counts[len(bars)] += 1
        density_curve_counts[len(density_curve)] += 1
        section_names = set(form.get("sections", [])) if isinstance(form.get("sections"), list) else set()
        for label, mapping in (("bars", bars), ("density_curve", density_curve)):
            if mapping and section_names and not set(mapping).issubset(section_names):
                section_key_mismatches.append(
                    f"{item.stable_id or item.index}: {label} keys {sorted(set(mapping) - section_names)} not in form.sections"
                )
        arrangement_rule_counts[count_list(arrangement.get("rules"))] += 1
        instrument_counts[count_list(payload.get("instruments"))] += 1
        conditional_counts[count_list(payload.get("conditionals"))] += 1
        rhythm_ref_counts[count_list(payload.get("rhythms"))] += 1
        maqam_ref_counts[count_list(melody.get("scales"))] += 1
        progression_ref_counts[count_list(harmony.get("progressions"))] += 1
        chord_ref_counts[count_list(harmony.get("chord_vocabulary"))] += 1
        todo_count += "todo" in payload
        verify_count += payload.get("verify") is True
        notes_count += "notes" in payload
        if len(arrangement_examples) < 12 and (arrangement or form or payload.get("conditionals")):
            arrangement_examples.append(
                f"{item.stable_id or item.index}: form={form!r}; arrangement={arrangement!r}; "
                f"conditionals={payload.get('conditionals')!r}; instruments={payload.get('instruments')!r}"
            )

    print(f"=== GENRE ARRANGEMENT SOURCE RECORDS: {len(cards)} ===")
    print(f"Top-level field presence: {dict(sorted(fields.items()))}")
    print(f"Tempo tuple frequencies: {dict(sorted(tempo_ranges.items()))}")
    print(f"Meter reference frequencies: {dict(sorted(meters.items()))}")
    print(f"Form section counts per card: {dict(sorted(form_sections.items()))}")
    print(f"Form bar-map entry counts per card: {dict(sorted(form_bar_counts.items()))}")
    print(f"Density-curve entry counts per card: {dict(sorted(density_curve_counts.items()))}")
    print(f"Form section key mismatches: {section_key_mismatches}")
    print(f"Arrangement rule counts per card: {dict(sorted(arrangement_rule_counts.items()))}")
    print(f"Instrument role counts per card: {dict(sorted(instrument_counts.items()))}")
    print(f"Conditional counts per card: {dict(sorted(conditional_counts.items()))}")
    print(f"Rhythm reference counts per card: {dict(sorted(rhythm_ref_counts.items()))}")
    print(f"Maqam reference counts per card: {dict(sorted(maqam_ref_counts.items()))}")
    print(f"Progression reference counts per card: {dict(sorted(progression_ref_counts.items()))}")
    print(f"Chord vocabulary reference counts per card: {dict(sorted(chord_ref_counts.items()))}")
    print(f"Cards with todo: {todo_count}; verify=true: {verify_count}; notes field: {notes_count}")
    print(f"Tempo records requiring review (nonpositive or typical outside range): {invalid_tempo_records}")
    print("Representative source structures:")
    for sample in arrangement_examples:
        print(f"  {sample[:2500]}")
    print("Read-only audit: source arrangement and role descriptors are not treated as executable instructions.")


if __name__ == "__main__":
    main()
