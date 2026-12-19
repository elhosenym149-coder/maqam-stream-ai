"""Explicit role/section remix operations over source maps and song structure."""
from __future__ import annotations

from dataclasses import replace
import math
from typing import Mapping

from .orchestration import (
    SongBrief,
    SourceChoice,
    SourceMap,
    resolve_source_cell,
)
from .structure import GenreStructurePlan, StructureSection


def _choice(source) -> SourceChoice:
    return SourceChoice(
        style_id=source.style_id,
        take=source.take,
        influence_strength=source.influence_strength,
        mixture_weight=source.mixture_weight,
        source_record_id=source.source_record_id,
        review_status=source.review_status,
    )


def swap_roles(
    source_map: SourceMap,
    brief: SongBrief,
    role_a: str,
    role_b: str,
) -> SourceMap:
    """Swap effective source cells for two roles in every section."""
    if role_a == role_b:
        return source_map
    if role_a not in brief.roles or role_b not in brief.roles:
        raise ValueError("both roles must exist in SongBrief")
    defaults = dict(source_map.defaults)
    if role_a in defaults and role_b in defaults:
        defaults[role_a], defaults[role_b] = defaults[role_b], defaults[role_a]
    elif role_a in defaults:
        defaults[role_b] = defaults.pop(role_a)
    elif role_b in defaults:
        defaults[role_a] = defaults.pop(role_b)

    overrides = dict(source_map.overrides)
    for section in brief.sections:
        cell_a = resolve_source_cell(source_map, section, role_a)
        cell_b = resolve_source_cell(source_map, section, role_b)
        overrides[(section, role_a)] = tuple(_choice(item) for item in cell_b.sources)
        overrides[(section, role_b)] = tuple(_choice(item) for item in cell_a.sources)
    return SourceMap(defaults=defaults, overrides=overrides)


def shift_source_weight(
    source_map: SourceMap,
    brief: SongBrief,
    section: str,
    role: str,
    style_id: str,
    new_weight: float,
) -> SourceMap:
    """Change one source's mixture weight in one cell; influence strength is untouched."""
    if section not in brief.sections or role not in brief.roles:
        raise ValueError("section and role must exist in SongBrief")
    if isinstance(new_weight, bool) or not isinstance(new_weight, (int, float)):
        raise ValueError("new_weight must be numeric")
    if not math.isfinite(float(new_weight)) or new_weight < 0:
        raise ValueError("new_weight must be finite and non-negative")
    cell = resolve_source_cell(source_map, section, role)
    found = False
    choices: list[SourceChoice] = []
    for item in cell.sources:
        if item.style_id == style_id:
            found = True
            choices.append(SourceChoice(
                item.style_id, item.take, item.influence_strength,
                float(new_weight), item.source_record_id, item.review_status,
            ))
        else:
            choices.append(_choice(item))
    if not found:
        raise ValueError(f"style {style_id!r} is not selected in {section}.{role}")
    overrides = dict(source_map.overrides)
    overrides[(section, role)] = tuple(choices)
    return SourceMap(defaults=dict(source_map.defaults), overrides=overrides)


def transfer_role_style(
    source_map: SourceMap,
    brief: SongBrief,
    section: str,
    role: str,
    style_id: str,
    *,
    take: str = "default",
    influence_strength: float = 1.0,
    source_record_id: str | None = None,
    review_status: str = "research_only",
) -> SourceMap:
    """Replace one section/role cell with an explicit style source."""
    if section not in brief.sections or role not in brief.roles:
        raise ValueError("section and role must exist in SongBrief")
    choice = SourceChoice(
        style_id=style_id,
        take=take,
        influence_strength=influence_strength,
        mixture_weight=1.0,
        source_record_id=source_record_id,
        review_status=review_status,
    )
    overrides = dict(source_map.overrides)
    overrides[(section, role)] = (choice,)
    return SourceMap(defaults=dict(source_map.defaults), overrides=overrides)


def morph_role_sources(
    source_map: SourceMap,
    brief: SongBrief,
    role: str,
    source_a: str,
    source_b: str,
    *,
    start_b_weight: float = 0.0,
    end_b_weight: float = 1.0,
) -> SourceMap:
    """Morph one role from source A to B across sections using explicit linear weights."""
    if role not in brief.roles:
        raise ValueError("role must exist in SongBrief")
    if not source_a.strip() or not source_b.strip() or source_a == source_b:
        raise ValueError("morph requires two distinct non-empty source IDs")
    for name, value in (("start_b_weight", start_b_weight), ("end_b_weight", end_b_weight)):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not 0 <= value <= 1:
            raise ValueError(f"{name} must be numeric in [0, 1]")
    overrides = dict(source_map.overrides)
    sections = brief.sections
    for index, section in enumerate(sections):
        ratio = 0.0 if len(sections) == 1 else index / (len(sections) - 1)
        b_weight = float(start_b_weight) + (float(end_b_weight) - float(start_b_weight)) * ratio
        existing = {item.style_id: item for item in resolve_source_cell(source_map, section, role).sources}
        a_old, b_old = existing.get(source_a), existing.get(source_b)
        a_strength = a_old.influence_strength if a_old else 1.0
        b_strength = b_old.influence_strength if b_old else 1.0
        a_choice = SourceChoice(
            source_a, a_old.take if a_old else "default", a_strength,
            1.0 - b_weight,
            a_old.source_record_id if a_old else None,
            a_old.review_status if a_old else "research_only",
        )
        b_choice = SourceChoice(
            source_b, b_old.take if b_old else "default", b_strength,
            b_weight,
            b_old.source_record_id if b_old else None,
            b_old.review_status if b_old else "research_only",
        )
        overrides[(section, role)] = (a_choice, b_choice)
    return SourceMap(defaults=dict(source_map.defaults), overrides=overrides)


def replace_structure_sections(
    structure: GenreStructurePlan,
    sections: tuple[StructureSection, ...],
) -> GenreStructurePlan:
    """Explicitly extend/cut/reorder a form; no new section lengths are inferred."""
    if not sections:
        raise ValueError("structure must retain at least one section")
    if any(not isinstance(item, StructureSection) for item in sections):
        raise ValueError("replacement sections must be StructureSection values")
    names = [item.name for item in sections]
    if len(set(names)) != len(names):
        raise ValueError("replacement structure section names must be unique")
    for item in sections:
        if type(item.bars) is not int or item.bars <= 0:
            raise ValueError("replacement section bars must be explicit positive integers")
    return replace(structure, sections=tuple(sections))


def resize_structure_bars(
    structure: GenreStructurePlan,
    bars_by_section: Mapping[str, int],
) -> GenreStructurePlan:
    """Extend/cut section lengths from explicit user bar counts."""
    known = {item.name for item in structure.sections}
    unknown = set(bars_by_section) - known
    if unknown:
        raise ValueError(f"bar resize references unknown sections: {sorted(unknown)}")
    updated = []
    for item in structure.sections:
        if item.name not in bars_by_section:
            updated.append(item)
            continue
        bars = bars_by_section[item.name]
        if type(bars) is not int or bars <= 0:
            raise ValueError(f"bars for {item.name!r} must be an explicit positive integer")
        updated.append(replace(item, bars=bars, duration_source="explicit_user_override"))
    return replace(structure, sections=tuple(updated))
