#!/usr/bin/env python3
"""Export an exact, review-only TSV inventory of rhythm source lanes from a ZIP pack."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

from maqam_stream.knowledge_import import load_knowledge_archive
from maqam_stream.lane_role_registry import collect_lane_review_inventory


def export_lane_review_template(archive_path: str | Path, output_path: str | Path) -> int:
    report = load_knowledge_archive(archive_path)
    inventory = collect_lane_review_inventory(report.records)
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow((
            "source_path", "source_lane", "pattern_count", "pattern_ids",
            "observed_symbols", "canonical_role", "review_status",
            "provenance", "confidence",
        ))
        for item in inventory:
            writer.writerow((
                item.source_path,
                item.source_lane,
                len(item.pattern_ids),
                ";".join(item.pattern_ids),
                "".join(item.observed_symbols),
                "",
                "research_only",
                "",
                "",
            ))
    print(f"archive_sha256={report.archive_sha256}")
    print(f"lane_source_pairs={len(inventory)}")
    print(f"import_warnings={len(report.warnings)}")
    print(f"output={destination}")
    return len(inventory)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="Path to the versioned MAQAM knowledge ZIP")
    parser.add_argument(
        "output",
        nargs="?",
        default="knowledge/source/v2-lane-role-review.tsv",
        help="Output TSV path (default: knowledge/source/v2-lane-role-review.tsv)",
    )
    args = parser.parse_args()
    export_lane_review_template(args.archive, args.output)


if __name__ == "__main__":
    main()
