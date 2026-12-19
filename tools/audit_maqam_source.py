#!/usr/bin/env python3
"""Print a lossless, read-only audit of source maqam records."""
from __future__ import annotations

import argparse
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
    for path in matches:
        print(f"\n=== MAQAM SOURCE: {path} ===")
        documents = list(yaml.safe_load_all(path.read_text(encoding="utf-8")))
        print(f"YAML documents: {len(documents)}")
        for doc_index, root in enumerate(documents):
            records = find_records(root)
            print(f"Document {doc_index}: {len(records)} object records")
            for record_id, record in records:
                total += 1
                print(f"\n--- RECORD {record_id} ---")
                print(f"Fields: {list(record)}")
                print(yaml.safe_dump(record, sort_keys=False, allow_unicode=True,
                                     default_flow_style=False, width=120).rstrip())
    print(f"\nTOTAL SOURCE MAQAM RECORDS: {total}")
    print("Read-only audit: no tuning, jins, sayr, ghammāz, cadence, or ornament semantics were inferred.")


if __name__ == "__main__":
    main()
