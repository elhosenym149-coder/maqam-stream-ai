#!/usr/bin/env python3
"""Print a bounded, source-faithful field audit of MAQAM DAW harmony YAML."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import Any

import yaml


def shape(value: Any) -> str:
    if isinstance(value, dict):
        return f"object(keys={list(value)[:24]!r})"
    if isinstance(value, list):
        return f"array(length={len(value)}, first_type={type(value[0]).__name__ if value else 'empty'})"
    return f"{type(value).__name__}({str(value)[:180]!r})"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_root", type=Path)
    args = parser.parse_args()
    matches = sorted(path for path in args.source_root.rglob("*.yaml")
                     if path.name.casefold() == "harmony.yaml")
    if not matches:
        raise SystemExit(f"No harmony.yaml found below {args.source_root}")
    for path in matches:
        print(f"\n=== HARMONY SOURCE: {path} ===")
        documents = list(yaml.safe_load_all(path.read_text(encoding="utf-8")))
        roots = [item for item in documents if isinstance(item, dict)]
        print(f"YAML documents: {len(documents)}; object documents: {len(roots)}")
        for doc_index, root in enumerate(roots):
            print(f"Document {doc_index} top-level fields: {list(root)}")
            chords = root.get("chords")
            if isinstance(chords, dict):
                print(f"All {len(chords)} chord records (id, names, semitones):")
                for record_id, record in chords.items():
                    if isinstance(record, dict):
                        name = record.get("name")
                        print(f"  {record_id}: name={name!r}; semitones={record.get('semitones')!r}; extra_fields={sorted(set(record) - {'name', 'semitones'})}")
                    else:
                        print(f"  {record_id}: non-object={shape(record)}")
            progressions = root.get("progressions")
            if isinstance(progressions, dict):
                print(f"All {len(progressions)} progression records (id, bars, flags):")
                for record_id, record in progressions.items():
                    if isinstance(record, dict):
                        flags = {key: record[key] for key in ("todo", "verify") if key in record}
                        print(f"  {record_id}: name={record.get('name')!r}; bars={record.get('bars')!r}; flags={flags!r}; notes={record.get('notes')!r}")
                    else:
                        print(f"  {record_id}: non-object={shape(record)}")
        print("Source file is read-only; this audit does not translate or modify records.")


if __name__ == "__main__":
    main()
