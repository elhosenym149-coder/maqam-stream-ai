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
            for family in ("chords", "progressions"):
                values = root.get(family)
                if not isinstance(values, dict):
                    print(f"{family}: absent or non-keyed ({shape(values)})")
                    continue
                print(f"{family}: {len(values)} keyed records")
                field_counts: Counter[str] = Counter()
                for record in values.values():
                    if isinstance(record, dict):
                        field_counts.update(str(key) for key in record)
                print(f"{family} field inventory: {dict(sorted(field_counts.items()))}")
                for record_id, record in list(values.items())[:4]:
                    print(f"{family}[{record_id!r}] shape: {shape(record)}")
                    if isinstance(record, dict):
                        print("  fields: " + "; ".join(
                            f"{key}={shape(value)}" for key, value in record.items()
                        ))
        print("Source file is read-only; this audit does not translate or modify records.")


if __name__ == "__main__":
    main()
