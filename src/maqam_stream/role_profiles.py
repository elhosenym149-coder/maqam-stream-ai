"""Formal role-to-genre-card field map and loss-preserving role extraction."""
from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, Mapping

from .source_adapters import AdaptedKnowledge


ROLE_FIELD_MAP: dict[str, tuple[str, ...]] = {
    "drums": ("rhythm_refs", "instrument_roles", "feel", "swing_ratio"),
    "percussion": ("rhythm_refs", "instrument_roles", "feel", "swing_ratio"),
    "bass": ("instrument_roles", "progression_refs", "rhythm_refs"),
    "harmony": ("harmony_type", "progression_refs", "chord_vocabulary_refs", "instrument_roles"),
    "pad": ("instrument_roles", "production"),
    "melody": ("melodic_systems", "maqam_refs", "instrument_roles"),
    "vocal": ("melodic_systems", "maqam_refs", "instrument_roles", "form_sections", "notes_source"),
    "fx": ("production", "arrangement_rules"),
    "production": ("production", "blend"),
}

_INSTRUMENT_ROLE = {
    "drums": "percussion",
    "percussion": "percussion",
    "bass": "bass",
    "harmony": "harmony",
    "pad": "pad",
    "melody": "melody",
    "vocal": "vocal",
    "fx": "fx",
}


def _freeze(value: Any) -> Any:
    if isinstance(value, Mapping):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(item) for item in value)
    if isinstance(value, (set, frozenset)):
        return frozenset(_freeze(item) for item in value)
    return value


@dataclass(frozen=True)
class RoleProfile:
    role: str
    source_record_id: str
    source_style_id: str
    review_status: str
    production_eligible: bool
    fields: Mapping[str, Any]
    missing_fields: tuple[str, ...]
    take: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "fields", _freeze(self.fields))


def extract_role_profile(
    record: AdaptedKnowledge,
    role: str,
    *,
    take: str = "default",
    require_production: bool = True,
) -> RoleProfile:
    """Extract only fields explicitly mapped to a role; preserve absent fields as missing."""
    if role not in ROLE_FIELD_MAP:
        raise ValueError(f"unsupported role {role!r}; define its field map before use")
    if record.category != "genre" or not record.normalized_fields:
        raise ValueError("role profiles require an adapted genre/style card")
    if record.normalized_fields.get("record_type") != "genre_style_card":
        raise ValueError("record is not a normalized genre style card")
    if require_production and not record.production_eligible:
        raise ValueError(
            f"style {record.source_stable_id!r} is not production eligible"
        )
    allowed = ROLE_FIELD_MAP[role]
    if take == "default" or take == "all":
        selected = allowed
    else:
        selected = tuple(item.strip() for item in take.split(",") if item.strip())
        unknown = set(selected) - set(allowed)
        if not selected or unknown:
            raise ValueError(
                f"take for role {role!r} must select fields from {allowed}; unknown={sorted(unknown)}"
            )
    source_fields = record.normalized_fields
    extracted: dict[str, Any] = {}
    missing: list[str] = []
    for field_name in selected:
        if field_name not in source_fields or source_fields[field_name] is None:
            missing.append(field_name)
            continue
        value = source_fields[field_name]
        if field_name == "instrument_roles":
            expected_role = _INSTRUMENT_ROLE.get(role, role)
            if not isinstance(value, list):
                missing.append(field_name)
                continue
            value = tuple(
                item for item in value
                if isinstance(item, dict) and item.get("role") == expected_role
            )
            if not value:
                missing.append(f"instrument_roles(role={expected_role})")
                continue
        extracted[field_name] = value
    return RoleProfile(
        role=role,
        source_record_id=record.knowledge_id,
        source_style_id=record.source_stable_id or record.knowledge_id,
        review_status=record.review_status,
        production_eligible=record.production_eligible,
        fields=extracted,
        missing_fields=tuple(missing),
        take=take,
    )
