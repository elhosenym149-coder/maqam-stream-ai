"""Source-backed maqam record registry.

Only explicitly reviewed/approved records are exposed for production use.
Unreviewed records remain visible to tooling but never silently replace the
legacy starter seed or enter the production resolver.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

from .maqam_schema import validate_maqam_record


PRODUCTION_REVIEW_STATUSES = frozenset({"reviewed", "approved"})


@dataclass(frozen=True)
class MaqamKnowledgeSet:
    records: tuple[dict[str, Any], ...]
    usable_records: tuple[dict[str, Any], ...]
    warnings: tuple[str, ...]


def load_maqam_records(path: str | Path) -> MaqamKnowledgeSet:
    """Load schema-validated JSON maqam records from a file or directory."""
    root = Path(path)
    if not root.exists():
        raise FileNotFoundError(root)
    sources = [root] if root.is_file() else sorted(root.rglob("*.json"))
    records: list[dict[str, Any]] = []
    usable: list[dict[str, Any]] = []
    warnings: list[str] = []
    seen: set[str] = set()

    for source in sources:
        if source.suffix.lower() != ".json":
            warnings.append(f"{source}: maqam registry currently accepts JSON only")
            continue
        try:
            document = json.loads(source.read_text(encoding="utf-8"))
        except Exception as exc:
            warnings.append(f"{source}: could not read JSON: {exc}")
            continue
        items = document if isinstance(document, list) else [document]
        if not items:
            warnings.append(f"{source}: no maqam records found")
            continue
        for index, item in enumerate(items):
            try:
                record = validate_maqam_record(item)
            except (TypeError, ValueError) as exc:
                warnings.append(f"{source} record {index}: invalid maqam record: {exc}")
                continue
            maqam_id = record["maqam_id"]
            if maqam_id in seen:
                warnings.append(f"{source} record {index}: duplicate maqam_id '{maqam_id}'")
                continue
            seen.add(maqam_id)
            records.append(record)
            status = record["review_status"].strip().casefold()
            if status in PRODUCTION_REVIEW_STATUSES:
                usable.append(record)
            else:
                warnings.append(
                    f"{source} record {index} ('{maqam_id}') is not production-eligible "
                    f"(review_status={record['review_status']!r})"
                )

    return MaqamKnowledgeSet(tuple(records), tuple(usable), tuple(warnings))
