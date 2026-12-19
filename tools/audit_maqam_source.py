#!/usr/bin/env python3
"""Print a lossless, read-only audit of source maqam records."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import Any

import yaml


def find_records(root: Any) -> list[tuple[str, dict[str, Any]]]:
    if not isinstance(root, dict):
        return []
    container = root.get("maqamat")
    if not isinstance(container, dict):
        container = root
    return [
        (str(record_id), record)
        for record_id, record in container.items()
        if isinstance(record, dict)
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_root", type=Path)
    args = parser.parse_args()
    matches = sorted(path for path in args.source_root.rglob("*.yaml")
                     if path.name.casefold() == "maqamat.yaml")
    if not matches:
        raise SystemExit(f"No maqamat.yaml found below {args.source_root}")

    total = 0
    field_counts: Counter[str] = Counter()
    cents_lengths: Counter[int] = Counter()
    octave_endpoints = 0
    microtonal_true = 0
    verify_true = 0
    todo_present = 0
    ajnas_records = 0
    alternate_upper_records = 0
    missing_execution_fields = Counter()

    for path in matches:
        print(f"\n=== MAQAM SOURCE: {path} ===")
        documents = list(yaml.safe_load_all(path.read_text(encoding="utf-8")))
        print(f"YAML documents: {len(documents)}")
        for doc_index, root in enumerate(documents):
            records = find_records(root)
            print(f"Document {doc_index}: {len(records)} object records")
            for record_id, record in records:
                total += 1
                field_counts.update(record.keys())
                cents = record.get("cents")
                if isinstance(cents, list):
                    cents_lengths[len(cents)] += 1
                    if cents and cents[-1] == 1200:
                        octave_endpoints += 1
                if record.get("microtonal") is True:
                    microtonal_true += 1
                if record.get("verify") is True:
                    verify_true += 1
                if "todo" in record:
                    todo_present += 1
                if isinstance(record.get("ajnas"), list):
                    ajnas_records += 1
                if isinstance(record.get("alt_upper"), list):
                    alternate_upper_records += 1
                for field in ("sayr", "ghammaz", "cadences", "ornaments"):
                    if field not in record:
                        missing_execution_fields[field] += 1
                print(f"\n--- RECORD {record_id} ---")
                print(f"Fields: {list(record)}")
                print(yaml.safe_dump(record, sort_keys=False, allow_unicode=True,
                                     default_flow_style=False, width=120).rstrip())

    print("\n=== MAQAM SOURCE SHAPE SUMMARY ===")
    print(f"Total records: {total}")
    print(f"Field presence: {dict(sorted(field_counts.items()))}")
    print(f"Cents array lengths: {dict(sorted(cents_lengths.items()))}")
    print(f"Records with explicit 1200-cent octave endpoint: {octave_endpoints}")
    print(f"Records marked microtonal=true: {microtonal_true}")
    print(f"Records with ajnas field: {ajnas_records}")
    print(f"Records with alt_upper field: {alternate_upper_records}")
    print(f"Records with verify=true: {verify_true}")
    print(f"Records with todo field: {todo_present}")
    print(f"Records missing execution fields: {dict(sorted(missing_execution_fields.items()))}")
    print("Read-only audit: no tuning, jins, sayr, ghammāz, cadence, or ornament semantics were inferred.")


if __name__ == "__main__":
    main()
