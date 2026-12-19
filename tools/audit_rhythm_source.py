#!/usr/bin/env python3
"""Print a read-only structural audit of all MAQAM DAW rhythm source records."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from maqam_stream.knowledge_import import load_knowledge_directory


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_root", type=Path)
    args = parser.parse_args()
    report = load_knowledge_directory(args.source_root)
    records = [
        item for item in report.records
        if Path(item.source_path).name.casefold().startswith("rhythms.")
    ]
    if not records:
        raise SystemExit(f"No rhythms.* source records found below {args.source_root}")

    fields: Counter[str] = Counter()
    meters: Counter[str] = Counter()
    steps: Counter[str] = Counter()
    symbols: set[str] = set()
    skeleton_lengths: Counter[int] = Counter()
    fill_variant_counts: Counter[int] = Counter()
    verify_count = 0
    todo_count = 0
    explicit_event_count = 0

    print(f"=== RHYTHM SOURCE RECORDS: {len(records)} ===")
    for item in sorted(records, key=lambda value: (value.source_path, value.stable_id or "")):
        payload = item.payload if isinstance(item.payload, dict) else {}
        fields.update(payload.keys())
        meter = payload.get("meter")
        if meter is not None:
            meters[str(meter)] += 1
        step_count = payload.get("steps_per_bar")
        if step_count is not None:
            steps[str(step_count)] += 1
        skeleton = payload.get("skeleton")
        if isinstance(skeleton, str):
            skeleton_lengths[len([char for char in skeleton if not char.isspace()])] += 1
            symbols.update(char for char in skeleton if not char.isspace())
        fills = payload.get("fill_variants")
        fill_variant_counts[len(fills) if isinstance(fills, list) else 0] += 1
        verify_count += payload.get("verify") is True
        todo_count += "todo" in payload
        explicit_event_count += isinstance(payload.get("strokes"), list) or isinstance(payload.get("events"), list)
        name = payload.get("name", {})
        if not isinstance(name, dict):
            name = {}
        print(
            f"{item.source_path} :: {item.stable_id or item.index} | "
            f"name={name.get('en') or name.get('ar')!r} | "
            f"meter={meter!r} | steps_per_bar={step_count!r} | "
            f"skeleton={skeleton!r} | fill_variants={fills!r} | "
            f"extra_fields={sorted(set(payload) - {'name', 'meter', 'steps_per_bar', 'skeleton', 'fill_variants', 'tempo_range'})!r}"
        )

    print("\n=== RHYTHM SOURCE SHAPE SUMMARY ===")
    print(f"Field presence: {dict(sorted(fields.items()))}")
    print(f"Meter values: {dict(sorted(meters.items()))}")
    print(f"steps_per_bar values: {dict(sorted(steps.items()))}")
    print(f"Skeleton lengths (non-whitespace symbols): {dict(sorted(skeleton_lengths.items()))}")
    print(f"Fill variant counts: {dict(sorted(fill_variant_counts.items()))}")
    print(f"Observed symbol alphabet (unmapped): {sorted(symbols)}")
    print(f"Records with verify=true: {verify_count}")
    print(f"Records with todo field: {todo_count}")
    print(f"Records with explicit strokes/events arrays: {explicit_event_count}")
    print("Read-only audit: meter/grid metadata is reported as supplied; no symbol-to-sound mapping is inferred.")


if __name__ == "__main__":
    main()
