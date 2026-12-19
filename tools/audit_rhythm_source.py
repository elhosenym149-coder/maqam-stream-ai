#!/usr/bin/env python3
"""Print a read-only structural audit of all MAQAM DAW rhythm source records."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import Any

from maqam_stream.knowledge_import import load_knowledge_directory


def describe_shape(value: Any) -> str:
    if isinstance(value, dict):
        return f"object(keys={list(value)[:20]!r})"
    if isinstance(value, list):
        first = type(value[0]).__name__ if value else "empty"
        return f"array(length={len(value)}, first_type={first})"
    return type(value).__name__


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
    grid_shapes: Counter[str] = Counter()
    grid_values: Counter[str] = Counter()
    lane_shapes: Counter[str] = Counter()
    lane_roles: Counter[str] = Counter()
    lane_symbols: set[str] = set()
    lane_pattern_lengths: Counter[int] = Counter()
    verify_count = 0
    todo_count = 0
    explicit_event_count = 0
    empty_skeleton_count = 0
    zero_step_count = 0
    step_skeleton_mismatches: list[str] = []
    grid_samples: list[str] = []
    lane_samples: list[str] = []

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
            if step_count == 0:
                zero_step_count += 1
        skeleton = payload.get("skeleton")
        if isinstance(skeleton, str):
            compact = [char for char in skeleton if not char.isspace()]
            skeleton_lengths[len(compact)] += 1
            symbols.update(compact)
            if not compact:
                empty_skeleton_count += 1
            if type(step_count) is int and step_count != len(compact):
                step_skeleton_mismatches.append(
                    f"{item.stable_id or item.index}: steps={step_count}, symbols={len(compact)}"
                )
        fills = payload.get("fill_variants")
        fill_variant_counts[len(fills) if isinstance(fills, list) else 0] += 1
        if isinstance(fills, list):
            for fill in fills:
                if isinstance(fill, str):
                    symbols.update(char for char in fill if not char.isspace())
        grid = payload.get("grid")
        lanes = payload.get("lanes")
        if grid is not None:
            grid_shapes[describe_shape(grid)] += 1
            if isinstance(grid, str):
                grid_values[grid] += 1
            if len(grid_samples) < 8:
                grid_samples.append(f"{item.stable_id or item.index}: {grid!r}"[:1000])
        if lanes is not None:
            lane_shapes[describe_shape(lanes)] += 1
            if isinstance(lanes, dict):
                for role, pattern in lanes.items():
                    lane_roles[str(role)] += 1
                    if isinstance(pattern, str):
                        compact_lane = [char for char in pattern if not char.isspace()]
                        lane_pattern_lengths[len(compact_lane)] += 1
                        lane_symbols.update(compact_lane)
            if len(lane_samples) < 8:
                lane_samples.append(f"{item.stable_id or item.index}: {lanes!r}"[:1000])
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
            f"grid_shape={describe_shape(grid) if grid is not None else 'missing'} | "
            f"lanes_shape={describe_shape(lanes) if lanes is not None else 'missing'} | "
            f"verify={payload.get('verify')!r} | todo={payload.get('todo')!r}"
        )

    print("\n=== RHYTHM SOURCE SHAPE SUMMARY ===")
    print(f"Field presence: {dict(sorted(fields.items()))}")
    print(f"Meter values: {dict(sorted(meters.items()))}")
    print(f"steps_per_bar values: {dict(sorted(steps.items()))}")
    print(f"Skeleton lengths (non-whitespace symbols): {dict(sorted(skeleton_lengths.items()))}")
    print(f"Fill variant counts: {dict(sorted(fill_variant_counts.items()))}")
    print(f"Observed symbol alphabet including fills (unmapped): {sorted(symbols)}")
    print(f"Records with verify=true: {verify_count}")
    print(f"Records with todo field: {todo_count}")
    print(f"Records with explicit strokes/events arrays: {explicit_event_count}")
    print(f"Empty skeleton records: {empty_skeleton_count}")
    print(f"Zero-step records: {zero_step_count}")
    print(f"Step/skeleton length mismatches: {step_skeleton_mismatches}")
    print(f"Grid shapes: {dict(sorted(grid_shapes.items()))}")
    print(f"Grid values: {dict(sorted(grid_values.items()))}")
    print(f"Lane shapes: {dict(sorted(lane_shapes.items()))}")
    print(f"Lane roles (field names): {dict(sorted(lane_roles.items()))}")
    print(f"Lane pattern lengths: {dict(sorted(lane_pattern_lengths.items()))}")
    print(f"Lane symbol alphabet (unmapped): {sorted(lane_symbols)}")
    print("Grid examples:")
    for sample in grid_samples:
        print(f"  {sample}")
    print("Lane examples:")
    for sample in lane_samples:
        print(f"  {sample}")
    print("Read-only audit: meter/grid metadata is reported as supplied; no symbol-to-sound mapping is inferred.")


if __name__ == "__main__":
    main()
