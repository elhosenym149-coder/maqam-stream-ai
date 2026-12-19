"""Exact-match, review-gated source rhythm lane to engine role resolver.

No aliases are inferred from spelling. Unknown, unreviewed, or conflicting
mappings are rejected for production use.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Iterable, Mapping, Any

from .knowledge_import import KnowledgeRecord


CANONICAL_ROLES = frozenset({
    "drums", "percussion", "bass", "harmony", "pad",
    "melody", "vocal", "fx", "production",
})
REVIEW_STATES = frozenset({"research_only", "reviewed", "approved", "blocked"})


@dataclass(frozen=True)
class LaneRoleMapping:
    source_lane: str
    canonical_role: str
    review_status: str = "research_only"
    provenance: str | None = None
    confidence: float | None = None
    source_path: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.source_lane, str) or not self.source_lane.strip():
            raise ValueError("source_lane must be a non-empty exact source label")
        if self.canonical_role not in CANONICAL_ROLES:
            raise ValueError(f"unsupported canonical role {self.canonical_role!r}")
        if self.review_status not in REVIEW_STATES:
            raise ValueError(f"unsupported review_status {self.review_status!r}")
        if self.provenance is not None and not isinstance(self.provenance, str):
            raise ValueError("provenance must be a string when supplied")
        if self.source_path is not None and (not isinstance(self.source_path, str) or not self.source_path.strip()):
            raise ValueError("source_path must be a non-empty exact source path when supplied")
        if self.confidence is not None:
            if isinstance(self.confidence, bool) or not isinstance(self.confidence, (int, float)):
                raise ValueError("confidence must be a number in [0, 1]")
            if not 0 <= self.confidence <= 1:
                raise ValueError("confidence must be a number in [0, 1]")


@dataclass(frozen=True)
class LaneRoleResolution:
    status: str
    source_lane: str
    canonical_role: str | None
    candidate: LaneRoleMapping | None
    warnings: tuple[str, ...]


@dataclass(frozen=True)
class LaneReviewItem:
    source_path: str
    source_lane: str
    pattern_ids: tuple[str, ...]
    observed_symbols: tuple[str, ...]


def collect_lane_review_inventory(
    records: Iterable[KnowledgeRecord],
) -> tuple[LaneReviewItem, ...]:
    """Collect exact source lane labels without assigning or guessing engine roles.

    The source path is part of the key because identically named lanes can have
    different semantics in different rhythm libraries.
    """
    grouped: dict[tuple[str, str], dict[str, Any]] = defaultdict(
        lambda: {"patterns": [], "symbols": set()}
    )
    for record in records:
        source_path = record.source_path.replace("\\", "/")
        filename = PurePosixPath(source_path).name.casefold()
        if not filename.startswith("rhythms."):
            continue
        lanes = record.payload.get("lanes")
        if not isinstance(lanes, dict):
            continue
        pattern_id = record.stable_id or f"index-{record.index}"
        for lane, sequence in lanes.items():
            if not isinstance(lane, str) or not lane.strip():
                continue
            item = grouped[(source_path, lane)]
            item["patterns"].append(pattern_id)
            if isinstance(sequence, str):
                item["symbols"].update(sequence)
    return tuple(
        LaneReviewItem(
            source_path=source_path,
            source_lane=lane,
            pattern_ids=tuple(sorted(set(data["patterns"]))),
            observed_symbols=tuple(sorted(data["symbols"])),
        )
        for (source_path, lane), data in sorted(grouped.items())
    )


def resolve_lane_role(
    source_lane: str,
    mappings: Iterable[LaneRoleMapping | Mapping[str, Any]],
    *,
    source_path: str | None = None,
    require_production: bool = True,
) -> LaneRoleResolution:
    """Resolve an exact lane label; never guess from substrings or similar names."""
    if not isinstance(source_lane, str) or not source_lane.strip():
        raise ValueError("source_lane must be a non-empty string")
    if source_path is not None and (not isinstance(source_path, str) or not source_path.strip()):
        raise ValueError("source_path must be a non-empty string when supplied")
    normalized_path = source_path.replace(chr(92), "/") if source_path is not None else None
    candidates: list[LaneRoleMapping] = []
    for item in mappings:
        mapping = item if isinstance(item, LaneRoleMapping) else LaneRoleMapping(**dict(item))
        if mapping.source_lane != source_lane:
            continue
        if mapping.source_path is None:
            candidates.append(mapping)
        elif normalized_path is not None and mapping.source_path.replace(chr(92), "/") == normalized_path:
            candidates.append(mapping)
    if not candidates:
        return LaneRoleResolution(
            "not_found", source_lane, None, None,
            (f"No exact lane-role mapping exists for {source_lane!r}",),
        )
    if len(candidates) > 1:
        return LaneRoleResolution(
            "ambiguous", source_lane, None, None,
            (f"Multiple mappings exist for exact source lane {source_lane!r}",),
        )
    candidate = candidates[0]
    if candidate.review_status == "blocked":
        return LaneRoleResolution(
            "blocked", source_lane, None, candidate,
            ("Lane-role mapping is explicitly blocked",),
        )
    if candidate.review_status not in {"reviewed", "approved"}:
        return LaneRoleResolution(
            "research_only", source_lane, None, candidate,
            ("Lane-role mapping has not passed human review",),
        )
    if not candidate.provenance or not candidate.provenance.strip():
        return LaneRoleResolution(
            "blocked", source_lane, None, candidate,
            ("Reviewed lane-role mapping has no provenance; production gate remains closed",),
        )
    if candidate.confidence is None:
        return LaneRoleResolution(
            "blocked", source_lane, None, candidate,
            ("Reviewed lane-role mapping has no explicit confidence; production gate remains closed",),
        )
    if require_production and candidate.review_status != "approved":
        return LaneRoleResolution(
            "research_only", source_lane, None, candidate,
            ("Mapping is reviewed but not approved for production",),
        )
    return LaneRoleResolution(
        "found", source_lane, candidate.canonical_role, candidate, (),
    )
