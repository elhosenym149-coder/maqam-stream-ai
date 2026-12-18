"""JSON harmony registry with strict review/provenance production gates."""
from __future__ import annotations
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .harmony_schema import validate_chord_definition, validate_progression_definition

PRODUCTION_REVIEW_STATUSES = frozenset({"reviewed", "approved"})


@dataclass(frozen=True)
class HarmonyKnowledgeSet:
    chords: tuple[dict[str, Any], ...]
    progressions: tuple[dict[str, Any], ...]
    usable_chords: tuple[dict[str, Any], ...]
    usable_progressions: tuple[dict[str, Any], ...]
    warnings: tuple[str, ...]


def load_harmony_records(path: str | Path) -> HarmonyKnowledgeSet:
    """Load explicit JSON chord/progression records; retain blocked valid records."""
    root = Path(path)
    if not root.exists():
        raise FileNotFoundError(root)
    sources = [root] if root.is_file() else sorted(root.rglob("*.json"))
    chords: list[dict[str, Any]] = []
    progressions: list[dict[str, Any]] = []
    usable_chords: list[dict[str, Any]] = []
    usable_progressions: list[dict[str, Any]] = []
    warnings: list[str] = []
    seen_chords: set[str] = set()
    seen_progressions: set[str] = set()

    for source in sources:
        if source.suffix.lower() != ".json":
            warnings.append(f"{source}: harmony registry currently accepts JSON only")
            continue
        try:
            document = json.loads(source.read_text(encoding="utf-8"))
        except Exception as exc:
            warnings.append(f"{source}: could not read JSON: {exc}")
            continue
        items = document if isinstance(document, list) else [document]
        if not items:
            warnings.append(f"{source}: no harmony records found")
            continue
        for index, item in enumerate(items):
            try:
                if isinstance(item, dict) and "chord_id" in item:
                    record = validate_chord_definition(item)
                    key = record["chord_id"]
                    if key in seen_chords:
                        warnings.append(f"{source} record {index}: duplicate chord_id {key!r}")
                        continue
                    seen_chords.add(key)
                    chords.append(record)
                    if record["review_status"].strip().casefold() in PRODUCTION_REVIEW_STATUSES:
                        usable_chords.append(record)
                    else:
                        warnings.append(f"{source} record {index} chord {key!r} is research-only")
                elif isinstance(item, dict) and "progression_id" in item:
                    record = validate_progression_definition(item)
                    key = record["progression_id"]
                    if key in seen_progressions:
                        warnings.append(f"{source} record {index}: duplicate progression_id {key!r}")
                        continue
                    seen_progressions.add(key)
                    progressions.append(record)
                    if record["review_status"].strip().casefold() in PRODUCTION_REVIEW_STATUSES:
                        usable_progressions.append(record)
                    else:
                        warnings.append(f"{source} record {index} progression {key!r} is research-only")
                else:
                    raise ValueError("record must contain chord_id or progression_id")
            except (TypeError, ValueError) as exc:
                warnings.append(f"{source} record {index}: invalid harmony record: {exc}")

    return HarmonyKnowledgeSet(
        tuple(chords), tuple(progressions), tuple(usable_chords),
        tuple(usable_progressions), tuple(warnings),
    )
