"""Lossless adapters from imported source records to a common knowledge envelope.

The adapter expands the source's keyed chord/progression dictionaries into
individual linked child records while retaining the complete parent container.
It does not assert musical truth or rewrite source-specific structures.
"""
from __future__ import annotations
from copy import deepcopy
from dataclasses import dataclass
from typing import Any, Iterable
from .knowledge_import import KnowledgeRecord

CATEGORIES = frozenset({"genre", "rhythm", "maqam", "harmony", "arrangement", "unknown"})
_REVIEWED = frozenset({"reviewed", "approved"})
_PLACEHOLDER_VALUES = frozenset({"unknown", "tbd", "pending", "none", "n/a", "not specified"})
_NESTED_HARMONY_MAPS = ("chords", "progressions")

@dataclass(frozen=True)
class AdaptedKnowledge:
    knowledge_id: str
    category: str
    source_path: str
    source_collection: str
    source_index: int
    source_stable_id: str | None
    display_name: str
    tags: tuple[str, ...]
    review_status: str
    production_eligible: bool
    warnings: tuple[str, ...]
    source_payload: dict[str, Any]
    parent_knowledge_id: str | None = None


def _tokens(value: Any) -> tuple[str, ...]:
    if isinstance(value, str):
        return (value.strip(),) if value.strip() else ()
    if isinstance(value, (list, tuple)):
        return tuple(str(item).strip() for item in value if str(item).strip())
    return ()


def _knowledge_id(record: KnowledgeRecord) -> str:
    stable_part = record.stable_id if record.stable_id is not None else f"index-{record.index}"
    return f"{record.source_path}::{record.collection}::{stable_part}"


def expand_nested_records(records: Iterable[KnowledgeRecord]) -> tuple[tuple[KnowledgeRecord, str | None], ...]:
    """Keep every parent and add individually addressable keyed harmony children."""
    expanded: list[tuple[KnowledgeRecord, str | None]] = []
    for record in records:
        expanded.append((record, None))
        if record.source_path.casefold().endswith("harmony.yaml"):
            parent_id = _knowledge_id(record)
            for field in _NESTED_HARMONY_MAPS:
                values = record.payload.get(field)
                if not isinstance(values, dict):
                    continue
                for child_index, (stable_id, payload) in enumerate(values.items()):
                    if not isinstance(payload, dict):
                        continue
                    child = KnowledgeRecord(
                        source_path=record.source_path,
                        collection=f"{record.collection}.{field}",
                        index=child_index,
                        stable_id=str(stable_id),
                        payload=payload,
                    )
                    expanded.append((child, parent_id))
    return tuple(expanded)


def _classify(record: KnowledgeRecord) -> str:
    path = record.source_path.casefold().replace("\\", "/")
    collection = record.collection.casefold()
    payload = record.payload
    keys = {str(key).casefold() for key in payload}

    # Specific IDs and source-family paths outrank generic nested fields.
    if "rhythm_id" in keys or collection.startswith("rhythms") or "/rhythms." in path:
        return "rhythm"
    if "maqam_id" in keys or collection in {"maqamat", "maqam", "scales"} or path.endswith("/maqamat.yaml"):
        return "maqam"
    if any(token in collection for token in ("chord", "progression", "harmony")) or any(
        token in path for token in ("chord", "progression", "harmony")
    ) or "chord" in keys or "progression" in keys:
        return "harmony"
    if ("genre_id" in keys or "style_id" in keys or "taxonomy" in keys
        or any(token in collection for token in ("genre", "style"))
        or any(token in path for token in ("genre", "style", "taxonomy"))):
        return "genre"
    if (any(token in collection for token in ("arrangement", "orchestration", "form"))
        or any(token in path for token in ("arrangement", "orchestration", "form"))
        or any(key in keys for key in ("arrangement", "sections", "orchestration"))):
        return "arrangement"
    return "unknown"


def _review_gate(payload: dict[str, Any]) -> tuple[str, bool, tuple[str, ...]]:
    status = str(payload.get("review_status", payload.get("status", "unreviewed"))).strip().casefold() or "unreviewed"
    if status not in _REVIEWED:
        return status, False, (f"review_status={status!r}; retained for research, not production",)
    provenance = payload.get("provenance", payload.get("sources"))
    if isinstance(provenance, dict):
        provenance = [provenance]
    if not isinstance(provenance, list) or not provenance:
        return status, False, ("reviewed record has no structured provenance; production gate remains closed",)
    def usable(value: Any) -> bool:
        return isinstance(value, str) and bool(value.strip()) and value.strip().casefold() not in _PLACEHOLDER_VALUES
    for item in provenance:
        if not isinstance(item, dict):
            continue
        source_id = item.get("source_id") or item.get("id")
        locator = item.get("locator") or item.get("url") or item.get("reference")
        license_value = item.get("license") or item.get("license_id")
        if all(usable(value) for value in (source_id, locator, license_value)):
            return status, True, ()
    return status, False, ("provenance must include non-placeholder source_id, locator, and license; production gate remains closed",)


def _adapt_one(record: KnowledgeRecord, parent_id: str | None = None) -> AdaptedKnowledge:
    category = _classify(record)
    payload = record.payload
    display_name = next((str(payload[key]).strip() for key in ("name", "name_en", "name_ar", "title", "label") if payload.get(key) not in (None, "")), record.stable_id or f"{record.collection} item {record.index + 1}")
    status, eligible, gate_warnings = _review_gate(payload)
    tags: list[str] = []
    for key in ("tags", "genres", "styles", "families", "instruments", "regions", "languages"):
        tags.extend(_tokens(payload.get(key)))
    warnings = list(gate_warnings)
    if category == "unknown":
        warnings.append("source category could not be classified; payload preserved unchanged")
    if record.stable_id is None:
        warnings.append("source record has no stable ID; generated envelope ID is path/index based")
    return AdaptedKnowledge(
        knowledge_id=_knowledge_id(record), category=category, source_path=record.source_path,
        source_collection=record.collection, source_index=record.index,
        source_stable_id=record.stable_id, display_name=display_name,
        tags=tuple(dict.fromkeys(tags)), review_status=status, production_eligible=eligible,
        warnings=tuple(warnings), source_payload=deepcopy(payload), parent_knowledge_id=parent_id,
    )


def adapt_record(record: KnowledgeRecord) -> AdaptedKnowledge:
    """Adapt one imported top-level record without dropping its original structure."""
    return _adapt_one(record)


def adapt_records(records: Iterable[KnowledgeRecord]) -> tuple[AdaptedKnowledge, ...]:
    """Adapt all parents and individually addressable nested chord/progression records."""
    return tuple(_adapt_one(record, parent_id) for record, parent_id in expand_nested_records(records))


def group_by_category(records: Iterable[KnowledgeRecord]) -> dict[str, tuple[AdaptedKnowledge, ...]]:
    """Return all source and nested records grouped by category, including unknown."""
    grouped: dict[str, list[AdaptedKnowledge]] = {category: [] for category in sorted(CATEGORIES)}
    for adapted in adapt_records(records):
        grouped[adapted.category].append(adapted)
    return {category: tuple(items) for category, items in grouped.items()}
