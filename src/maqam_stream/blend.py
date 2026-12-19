"""Explicit pairwise style-compatibility resolver.

No genre compatibility is inferred from names, taxonomy proximity or shared
instruments. A pair is compatible only when a reviewed rule says so.
"""
from __future__ import annotations

from dataclasses import dataclass

from .orchestration import Diagnostic, ResolvedSourceCell, SongBrief, SourceMap, validate_source_map_for_brief


@dataclass(frozen=True)
class BlendCompatibilityRule:
    style_a: str
    style_b: str
    compatibility: float
    allowed: bool
    review_status: str
    provenance_id: str

    def __post_init__(self) -> None:
        if not self.style_a.strip() or not self.style_b.strip():
            raise ValueError("blend rule requires two style IDs")
        if self.style_a == self.style_b:
            raise ValueError("blend rule must describe two different styles")
        if isinstance(self.compatibility, bool) or not isinstance(self.compatibility, (int, float)) or not 0 <= self.compatibility <= 1:
            raise ValueError("compatibility must be numeric in [0, 1]")
        if not isinstance(self.allowed, bool):
            raise ValueError("allowed must be a boolean")
        if self.review_status not in {"research_only", "reviewed", "approved", "blocked"}:
            raise ValueError("invalid blend rule review_status")
        if not self.provenance_id.strip():
            raise ValueError("blend rule requires provenance_id")

    @property
    def pair(self) -> tuple[str, str]:
        return tuple(sorted((self.style_a, self.style_b)))


@dataclass(frozen=True)
class BlendRuleBook:
    rules: tuple[BlendCompatibilityRule, ...]

    def __post_init__(self) -> None:
        pairs = [rule.pair for rule in self.rules]
        if len(set(pairs)) != len(pairs):
            raise ValueError("duplicate style-pair compatibility rule")


@dataclass(frozen=True)
class BlendPairDecision:
    style_a: str
    style_b: str
    compatibility: float
    allowed: bool
    provenance_id: str


@dataclass(frozen=True)
class BlendCellResolution:
    section: str
    role: str
    sources: ResolvedSourceCell
    pair_decisions: tuple[BlendPairDecision, ...]
    diagnostics: tuple[Diagnostic, ...]


def resolve_blend_cell(
    cell: ResolvedSourceCell,
    rulebook: BlendRuleBook,
    *,
    require_complete_rules: bool = True,
    require_reviewed_rules: bool = True,
) -> BlendCellResolution:
    """Check every distinct style pair; never synthesize a missing compatibility score."""
    rules = {rule.pair: rule for rule in rulebook.rules}
    style_ids = tuple(dict.fromkeys(item.style_id for item in cell.sources))
    decisions: list[BlendPairDecision] = []
    diagnostics: list[Diagnostic] = []
    for index, style_a in enumerate(style_ids):
        for style_b in style_ids[index + 1:]:
            pair = tuple(sorted((style_a, style_b)))
            rule = rules.get(pair)
            path = f"{cell.section}.{cell.role}"
            if rule is None:
                message = f"No explicit compatibility rule exists for style pair {pair!r}."
                if require_complete_rules:
                    raise ValueError(message)
                diagnostics.append(Diagnostic("BLEND_RULE_MISSING", message, "warning", path))
                continue
            if rule.review_status == "blocked":
                raise ValueError(f"style pair {pair!r} is explicitly blocked")
            if require_reviewed_rules and rule.review_status not in {"reviewed", "approved"}:
                raise ValueError(f"style pair {pair!r} is not reviewed/approved")
            if not rule.allowed:
                raise ValueError(f"style pair {pair!r} is marked incompatible by {rule.provenance_id}")
            decisions.append(BlendPairDecision(
                style_a=pair[0],
                style_b=pair[1],
                compatibility=float(rule.compatibility),
                allowed=rule.allowed,
                provenance_id=rule.provenance_id,
            ))
            if rule.review_status == "research_only":
                diagnostics.append(Diagnostic(
                    "BLEND_RULE_RESEARCH_ONLY",
                    f"Compatibility rule for {pair!r} is research-only.",
                    "warning", path,
                ))
    return BlendCellResolution(
        cell.section, cell.role, cell, tuple(decisions), tuple(diagnostics)
    )


def resolve_style_blend(
    source_map: SourceMap,
    brief: SongBrief,
    rulebook: BlendRuleBook,
    *,
    require_complete_rules: bool = True,
    require_reviewed_rules: bool = True,
) -> tuple[BlendCellResolution, ...]:
    """Resolve the full section × role blend grid under explicit compatibility rules."""
    cells = validate_source_map_for_brief(source_map, brief)
    return tuple(
        resolve_blend_cell(
            cell, rulebook,
            require_complete_rules=require_complete_rules,
            require_reviewed_rules=require_reviewed_rules,
        )
        for cell in cells
    )
