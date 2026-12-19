"""Review-gated genre form compiler.

Only explicit section order and positive bar counts are executable here. Free-form
arrangement rules, conditionals and density curves are preserved as source material
but are never interpreted as code or used to invent durations.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from .knowledge_index import KnowledgeIndex


@dataclass(frozen=True)
class StructureSection:
    name: str
    bars: int
    energy: float | None
    duration_source: str


@dataclass(frozen=True)
class GenreStructurePlan:
    genre_id: str
    knowledge_id: str
    sections: tuple[StructureSection, ...]
    tempo_min_bpm: int | float | None
    tempo_max_bpm: int | float | None
    meters_source: tuple[object, ...]
    diagnostics: tuple[str, ...]


def compile_genre_structure(
    knowledge_index: KnowledgeIndex,
    genre_id: str,
    *,
    section_order: tuple[str, ...] | None = None,
    bars_override: Mapping[str, int] | None = None,
    energy_override: Mapping[str, float] | None = None,
) -> GenreStructurePlan:
    """Compile a genre's explicit form data; never infer missing bars or energy."""
    resolution = knowledge_index.lookup("genre", genre_id)
    if resolution.status != "found" or resolution.record is None:
        raise ValueError(
            f"genre {genre_id!r} is not production eligible: {resolution.status}; "
            + "; ".join(resolution.warnings)
        )
    record = resolution.record
    profile = record.normalized_fields or {}
    if profile.get("record_type") != "genre_style_card":
        raise ValueError(f"genre {genre_id!r} has no normalized genre style profile")

    raw_sections = profile.get("form_sections")
    if not isinstance(raw_sections, list) or not raw_sections:
        raw_sections = profile.get("typical_structure")
    if not isinstance(raw_sections, list) or not raw_sections:
        raise ValueError(f"genre {genre_id!r} has no explicit form section sequence")
    if any(not isinstance(item, str) or not item.strip() for item in raw_sections):
        raise ValueError("genre form sections must be explicit non-empty strings")
    canonical = tuple(raw_sections)
    if len(set(canonical)) != len(canonical):
        raise ValueError("genre form contains duplicate section names")

    order = section_order or canonical
    if len(set(order)) != len(order) or set(order) != set(canonical):
        raise ValueError("section_order must be an exact permutation of the source form sections")

    source_bars = profile.get("form_bars_source")
    if source_bars is None:
        source_bars = {}
    if not isinstance(source_bars, dict):
        raise ValueError("form.bars must be a section-to-bars mapping to be executable")
    bars_override = dict(bars_override or {})
    energy_override = dict(energy_override or {})
    unknown_bars = set(bars_override) - set(canonical)
    unknown_energy = set(energy_override) - set(canonical)
    if unknown_bars or unknown_energy:
        raise ValueError(
            f"overrides reference unknown sections: {sorted(unknown_bars | unknown_energy)}"
        )

    sections: list[StructureSection] = []
    missing: list[str] = []
    for name in order:
        if name in bars_override:
            bars = bars_override[name]
            source = "explicit_user_override"
        else:
            bars = source_bars.get(name)
            source = "source_form_bars"
        if type(bars) is not int or bars <= 0:
            missing.append(name)
            continue
        energy = energy_override.get(name)
        if energy is not None and (
            isinstance(energy, bool) or not isinstance(energy, (int, float)) or not 0.0 <= energy <= 1.0
        ):
            raise ValueError(f"energy override for {name!r} must be numeric in [0, 1]")
        sections.append(StructureSection(name, bars, float(energy) if energy is not None else None, source))
    if missing:
        raise ValueError(
            "explicit positive bar counts are missing for sections: " + ", ".join(missing)
            + "; provide explicit bars_override values rather than inferring durations"
        )

    diagnostics = (
        "Arrangement rules, conditionals and density curves remain preserved source data; "
        "they are not executed by this compiler.",
    )
    return GenreStructurePlan(
        genre_id=genre_id,
        knowledge_id=record.knowledge_id,
        sections=tuple(sections),
        tempo_min_bpm=profile.get("tempo_min_bpm"),
        tempo_max_bpm=profile.get("tempo_max_bpm"),
        meters_source=tuple(profile.get("meters", ())),
        diagnostics=diagnostics,
    )



def arrangement_sections_from_structure(
    structure: GenreStructurePlan,
    section_bindings: Mapping[str, Mapping[str, object]],
) -> list[dict[str, object]]:
    """Bridge a compiled genre form to render-plan sections using explicit bindings.

    Every section must receive explicit harmony, bass and melody material. Energy
    may come from a caller override or a previously explicit structure override.
    """
    from copy import deepcopy

    expected_names = tuple(section.name for section in structure.sections)
    if set(section_bindings) != set(expected_names):
        missing = set(expected_names) - set(section_bindings)
        extra = set(section_bindings) - set(expected_names)
        raise ValueError(
            f"section bindings must exactly cover the structure; "
            f"missing={sorted(missing)}, extra={sorted(extra)}"
        )
    output: list[dict[str, object]] = []
    for section in structure.sections:
        binding = section_bindings[section.name]
        if not isinstance(binding, Mapping):
            raise ValueError(f"binding for {section.name!r} must be an object")
        allowed = {
            "energy", "harmony_progression_id", "harmony_root_midi",
            "bass_progression_id", "melody",
        }
        unknown = set(binding) - allowed
        if unknown:
            raise ValueError(
                f"unknown arrangement binding fields for {section.name!r}: {sorted(unknown)}"
            )
        energy = binding.get("energy", section.energy)
        if isinstance(energy, bool) or not isinstance(energy, (int, float)) or not 0.0 <= energy <= 1.0:
            raise ValueError(f"section {section.name!r} requires explicit energy in [0, 1]")
        harmony_id = binding.get("harmony_progression_id")
        bass_id = binding.get("bass_progression_id")
        root = binding.get("harmony_root_midi")
        melody = binding.get("melody")
        if not isinstance(harmony_id, str) or not harmony_id.strip():
            raise ValueError(f"section {section.name!r} requires harmony_progression_id")
        if not isinstance(bass_id, str) or not bass_id.strip():
            raise ValueError(f"section {section.name!r} requires bass_progression_id")
        if type(root) is not int or not 0 <= root <= 127:
            raise ValueError(f"section {section.name!r} requires harmony_root_midi in [0, 127]")
        if not isinstance(melody, Mapping) or not isinstance(melody.get("events"), list) or not melody["events"]:
            raise ValueError(f"section {section.name!r} requires explicit melody events")
        output.append({
            "name": section.name,
            "bars": section.bars,
            "energy": float(energy),
            "harmony_progression_id": harmony_id,
            "harmony_root_midi": root,
            "bass_progression_id": bass_id,
            "melody": deepcopy(dict(melody)),
        })
    return output
