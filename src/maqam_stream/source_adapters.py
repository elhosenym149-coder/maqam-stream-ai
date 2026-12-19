"""Lossless adapters from imported source records to a common knowledge envelope.

Source-specific profiles are derived only from fields actually present. The
complete source payload is retained, and no inferred musical facts are added.
"""
from __future__ import annotations
from copy import deepcopy
from dataclasses import dataclass
from typing import Any, Iterable
from .knowledge_import import KnowledgeRecord
from .harmony_source import normalize_source_chord, normalize_source_progression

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
    source_sha256: str | None
    display_name: str
    tags: tuple[str, ...]
    review_status: str
    production_eligible: bool
    warnings: tuple[str, ...]
    source_payload: dict[str, Any]
    source_sha256: str | None = None
    parent_knowledge_id: str | None = None
    normalized_fields: dict[str, Any] | None = None


def _tokens(value: Any) -> tuple[str, ...]:
    if isinstance(value, str):
        return (value.strip(),) if value.strip() else ()
    if isinstance(value, (list, tuple)):
        return tuple(str(item).strip() for item in value if str(item).strip())
    return ()


def _as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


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
                        source_sha256=record.source_sha256,
                    )
                    expanded.append((child, parent_id))
    return tuple(expanded)


def _classify(record: KnowledgeRecord) -> str:
    path = record.source_path.casefold().replace("\\", "/")
    collection = record.collection.casefold()
    payload = record.payload
    keys = {str(key).casefold() for key in payload}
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


def _normalize_fields(record: KnowledgeRecord, category: str) -> dict[str, Any]:
    payload = record.payload
    if category == "genre" and record.stable_id is not None and "names" in payload and "taxonomy" in payload:
        names = _as_dict(payload.get("names"))
        taxonomy = _as_dict(payload.get("taxonomy"))
        tempo = _as_dict(payload.get("tempo"))
        bpm = _as_dict(tempo.get("bpm"))
        melody = _as_dict(payload.get("melody"))
        harmony = _as_dict(payload.get("harmony"))
        form = _as_dict(payload.get("form"))
        arrangement = _as_dict(payload.get("arrangement"))
        return {
            "profile_schema_version": "maqam-stream.genre-profile/1.0",
            "record_type": "genre_style_card",
            "name_ar": names.get("ar"),
            "name_en": names.get("en"),
            "aliases": _as_list(names.get("aliases")),
            "taxonomy_level": taxonomy.get("level"),
            "taxonomy_parent": taxonomy.get("parent"),
            "taxonomy_children": _as_list(taxonomy.get("children")),
            "taxonomy_hybrids": _as_list(taxonomy.get("hybrids")),
            "taxonomy_influences": _as_list(taxonomy.get("influences")),
            "tempo_min_bpm": bpm.get("min"),
            "tempo_max_bpm": bpm.get("max"),
            "tempo_typical_bpm": bpm.get("typical"),
            "tempo_source": deepcopy(payload.get("tempo")),
            "feel": _as_list(tempo.get("feel")),
            "swing_ratio": tempo.get("swing_ratio"),
            "meter_source": deepcopy(payload.get("meter")),
            "meters": _as_list(payload.get("meter")),
            "rhythm_refs": _as_list(payload.get("rhythms")),
            "melodic_systems": _as_list(melody.get("systems")),
            "maqam_refs": _as_list(melody.get("scales")),
            "harmony_type": harmony.get("type"),
            "progression_refs": _as_list(harmony.get("progressions")),
            "chord_vocabulary_refs": _as_list(harmony.get("chord_vocabulary")),
            "instrument_roles": _as_list(payload.get("instruments")),
            "form_sections": _as_list(form.get("sections")),
            "typical_structure": _as_list(form.get("typical_structure")),
            "form_bars_source": deepcopy(form.get("bars")),
            "arrangement_rules": _as_list(arrangement.get("rules")),
            "density_curve_source": deepcopy(arrangement.get("density_curve")),
            "conditionals": _as_list(payload.get("conditionals")),
            "instrument_roles": _as_list(payload.get("instruments")),
            "origin_source": deepcopy(payload.get("origin")),
            "mixes_source": deepcopy(payload.get("mixes")),
            "verify_source": deepcopy(payload.get("verify")),
            "notes_source": deepcopy(payload.get("notes")),
            "production": deepcopy(_as_dict(payload.get("production"))),
            "blend": deepcopy(_as_dict(payload.get("blend"))),
            "references": deepcopy(_as_dict(payload.get("references"))),
            "todo": deepcopy(payload.get("todo")),
            "arrangement_rules_review_required": True,
            "conditionals_review_required": True,
            "instrument_ids_review_required": True,
        }
    if category == "rhythm":
        name = _as_dict(payload.get("name"))
        meter_raw = payload.get("meter")
        numerator = denominator = None
        if isinstance(meter_raw, str) and "/" in meter_raw:
            parts = meter_raw.split("/", 1)
            try:
                numerator, denominator = int(parts[0]), int(parts[1])
            except ValueError:
                numerator = denominator = None
        tempo = _as_list(payload.get("tempo_range"))
        return {
            "profile_schema_version": "maqam-stream.rhythm-source-profile/1.0",
            "record_type": "rhythm_pattern",
            "name_ar": name.get("ar"),
            "name_en": name.get("en"),
            "meter_source": meter_raw,
            "meter_numerator": numerator,
            "meter_denominator": denominator,
            "steps_per_bar": payload.get("steps_per_bar"),
            "skeleton_source": payload.get("skeleton"),
            "fill_variants_source": deepcopy(_as_list(payload.get("fill_variants"))),
            "grid_source": deepcopy(payload.get("grid")),
            "lanes_source": deepcopy(payload.get("lanes")),
            "tempo_range_source": deepcopy(payload.get("tempo_range")),
            "notes_source": deepcopy(payload.get("notes")),
            "todo_source": deepcopy(payload.get("todo")),
            "verify_source": deepcopy(payload.get("verify")),
            "feel_source": deepcopy(payload.get("feel")),
            "swing_ratio_source": deepcopy(payload.get("swing_ratio")),
            "tempo_min_bpm": tempo[0] if len(tempo) >= 2 else None,
            "tempo_max_bpm": tempo[1] if len(tempo) >= 2 else None,
            "stroke_alphabet_review_required": True,
            "grid_review_required": True,
            "lanes_review_required": True,
        }
    if category == "maqam":
        name = _as_dict(payload.get("name"))
        cents = _as_list(payload.get("cents"))
        return {
            "profile_schema_version": "maqam-stream.maqam-source-profile/1.0",
            "record_type": "maqam_scale_source",
            "name_ar": name.get("ar"),
            "name_en": name.get("en"),
            "scale_cents_source": deepcopy(cents),
            "octave_endpoint_present": bool(cents and cents[-1] == 1200),
            "ajnas_source": deepcopy(_as_list(payload.get("ajnas"))),
            "alternate_upper_ajnas_source": deepcopy(_as_list(payload.get("alt_upper"))),
            "tonic_default_source": payload.get("tonic_default"),
            "microtonal_source": payload.get("microtonal"),
            "verify_source": deepcopy(payload.get("verify")),
            "todo_source": deepcopy(payload.get("todo")),
            "notes_source": deepcopy(payload.get("notes")),
            "references_source": deepcopy(payload.get("references")),
            "degree_numbering_review_required": True,
        }
    if category == "harmony":
        if record.collection.endswith(".chords"):
            candidate = normalize_source_chord(record.stable_id or f"index-{record.index}", payload)
            return {
                "profile_schema_version": "maqam-stream.harmony-source-profile/1.1",
                **candidate,
            }
        if record.collection.endswith(".progressions"):
            candidate = normalize_source_progression(record.stable_id or f"index-{record.index}", payload)
            return {
                "profile_schema_version": "maqam-stream.harmony-source-profile/1.1",
                **candidate,
            }
        kind = "harmony_library_container" if "chords" in payload or "progressions" in payload else "harmony_source_record"
        return {
            "profile_schema_version": "maqam-stream.harmony-source-profile/1.1",
            "record_type": kind,
            "definition_source": deepcopy(payload),
        }
    return {}


def _adapt_one(record: KnowledgeRecord, parent_id: str | None = None) -> AdaptedKnowledge:
    category = _classify(record)
    payload = record.payload
    normalized = _normalize_fields(record, category)
    display_name = next((str(payload[key]).strip() for key in ("name", "name_en", "name_ar", "title", "label") if payload.get(key) not in (None, "")), record.stable_id or f"{record.collection} item {record.index + 1}")
    if category == "genre" and normalized.get("name_en"):
        display_name = str(normalized["name_en"])
    elif category in {"rhythm", "maqam"} and normalized.get("name_en"):
        display_name = str(normalized["name_en"])
    status, eligible, gate_warnings = _review_gate(payload)
    tags: list[str] = []
    for key in ("tags", "genres", "styles", "families", "instruments", "regions", "languages"):
        tags.extend(_tokens(payload.get(key)))
    warnings = list(gate_warnings)
    if category == "unknown":
        warnings.append("source category could not be classified; source payload preserved unchanged")
    if record.stable_id is None:
        warnings.append("source record has no stable ID; generated envelope ID is path/index based")
    if category == "rhythm":
        warnings.append("source skeleton alphabet has not been translated into validated stroke events")
    if category == "maqam":
        warnings.append("source degree numbering and octave endpoint require expert/schema review")
    return AdaptedKnowledge(
        knowledge_id=_knowledge_id(record), category=category, source_path=record.source_path,
        source_collection=record.collection, source_index=record.index,
        source_stable_id=record.stable_id, source_sha256=record.source_sha256,
        display_name=display_name,
        tags=tuple(dict.fromkeys(tags)), review_status=status, production_eligible=eligible,
        warnings=tuple(warnings), source_payload=deepcopy(payload),
        source_sha256=record.source_sha256, parent_knowledge_id=parent_id,
        normalized_fields=normalized,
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
