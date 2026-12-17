#!/usr/bin/env python3
"""Safely restore the MAQAM DAW Knowledge ZIP into a source directory."""
from __future__ import annotations

import argparse
from pathlib import Path
import zipfile


REPO_ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "archive",
        type=Path,
        help="Path to the original maqam-daw-knowledge ZIP archive",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO_ROOT / "knowledge/source/extracted",
        help="Extraction directory (default: knowledge/source/extracted)",
    )
    args = parser.parse_args()

    if not args.archive.is_file():
        raise SystemExit(f"Archive not found: {args.archive}")
    args.output.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(args.archive) as archive:
        bad_member = archive.testzip()
        if bad_member is not None:
            raise SystemExit(f"Corrupt ZIP member: {bad_member}")
        root = args.output.resolve()
        for member in archive.infolist():
            target = (args.output / member.filename).resolve()
            if target != root and root not in target.parents:
                raise SystemExit(f"Unsafe archive path: {member.filename}")
        archive.extractall(args.output)
        count = len(archive.infolist())

    print(f"Restored {count} archive entries to {args.output}")


if __name__ == "__main__":
    main()
