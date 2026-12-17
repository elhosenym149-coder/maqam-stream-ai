"""Lossless adapters from imported source records to a common knowledge envelope.

These adapters classify and index source knowledge; they do not assert musical
truth or rewrite source-specific structures into production engine data.
"""
from __future__ import annotations
from copy import deepcopy
from dataclasses import dataclass
from typing import Any, Iterable
from .knowledge_import import KnowledgeRecord

CATEGORIES = frozenset({"genre", "rhythm", "maqam", "harmony", "arrangement", "unknown"})
_REVIEWED = frozenset({"reviewed", "approved"})
_PLACEHOLDER_VALUES = frozenset({"unknown", "tbd", "pending", "none", "n/a", "not specified"})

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

def _tokens(value: Any) -> tuple[str, ...]:
    if isinstance(value, str):
        return (value.strip(),) if value.strip() else ()
    if isinstance(value, (list, tuple)):
        return tuple(str(item).strip() for item in value if str(item).strip())
    return ()

def _classify(record: KnowledgeRecord) -> str:
    path = record.source_path.casefold().replace("\\", "/")
    collection = record.collection.casefold()
    payload = record.payload
    keys = {str(key).casefold() for key in payload}

    # Specific identifiers and source-family paths take priority over generic
    # nested fields such as "sections", which also occur inside genre cards.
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

def adapt_record(record: KnowledgeRecord) -> AdaptedKnowledge:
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
    stable_part = record.stable_id if record.stable_id is not None else f"index-{record.index}"
    return AdaptedKnowledge(
        knowledge_id=f"{record.source_path}::{record.collection}::{stable_part}",
        category=category, source_path=record.source_path, source_collection=record.collection,
        source_index=record.index, source_stable_id=record.stable_id, display_name=display_name,
        tags=tuple(dict.fromkeys(tags)), review_status=status, production_eligible=eligible,
        warnings=tuple(warnings), source_payload=deepcopy(payload),
    )

def adapt_records(records: Iterable[KnowledgeRecord]) -> tuple[AdaptedKnowledge, ...]:
    return tuple(adapt_record(record) for record in records)

def group_by_category(records: Iterable[KnowledgeRecord]) -> dict[str, tuple[AdaptedKnowledge, ...]]:
    grouped: dict[str, list[AdaptedKnowledge]] = {category: [] for category in sorted(CATEGORIES)}
    for adapted in adapt_records(records):
        grouped[adapted.category].append(adapted)
    return {category: tuple(items) for category, items in grouped.items()}
