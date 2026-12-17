"""Resolve reviewed source knowledge into engine-safe definitions."""
from __future__ import annotations
from dataclasses import dataclass

from .knowledge import MaqamDefinition, get_maqam
from .knowledge_index import KnowledgeIndex


@dataclass(frozen=True)
class ResolvedMaqam:
    definition: MaqamDefinition
    source: str
    source_knowledge_id: str | None
    warnings: tuple[str, ...]


def _source_intervals(values: object, octave_endpoint_present: bool) -> tuple[int, ...] | None:
    if not isinstance(values, list) or len(values) < 6:
        return None
    if any(not isinstance(value, int) or isinstance(value, bool) for value in values):
        return None
    intervals = list(values)
    if octave_endpoint_present:
        if intervals[-1] != 1200:
            return None
        intervals.pop()
    if len(intervals) < 5 or intervals[0] != 0:
        return None
    if any(value < 0 or value >= 1200 for value in intervals):
        return None
    if any(right <= left for left, right in zip(intervals, intervals[1:])):
        return None
    return tuple(intervals)


def resolve_maqam(
    maqam_id: str,
    knowledge_index: KnowledgeIndex | None = None,
) -> ResolvedMaqam:
    """Use a reviewed source scale when safe; otherwise fall back explicitly to a starter seed."""
    warnings: list[str] = []
    if knowledge_index is not None:
        resolution = knowledge_index.lookup("maqam", maqam_id)
        if resolution.status == "found" and resolution.record is not None:
            profile = resolution.record.normalized_fields or {}
            intervals = _source_intervals(
                profile.get("scale_cents_source"),
                bool(profile.get("octave_endpoint_present")),
            )
            if intervals is not None:
                definition = MaqamDefinition(
                    maqam_id=maqam_id,
                    name=str(profile.get("name_en") or resolution.record.display_name),
                    intervals_cents=intervals,
                    review_status=resolution.record.review_status,
                    notes=f"Resolved from reviewed source record {resolution.record.knowledge_id}.",
                )
                return ResolvedMaqam(definition, "reviewed_source", resolution.record.knowledge_id, ())
            warnings.append("Reviewed source maqam intervals did not pass the engine-safe cents validation.")
        elif resolution.status == "blocked":
            warnings.extend(resolution.warnings)
        elif resolution.status == "ambiguous":
            warnings.extend(resolution.warnings)
        elif resolution.status == "not_found":
            warnings.extend(resolution.warnings)

    try:
        seed = get_maqam(maqam_id)
    except ValueError as exc:
        if warnings:
            raise ValueError(f"{exc}; source resolver warnings: {'; '.join(warnings)}") from exc
        raise
    warnings.append("Using built-in starter maqam seed; it is approximate and not source-reviewed.")
    return ResolvedMaqam(seed, "starter_seed", None, tuple(warnings))
