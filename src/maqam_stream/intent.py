"""Strict structured intent payload parser for prompt-worker or options-mode output.

Natural-language understanding is external to this module. This module validates
candidate briefs and their source maps without guessing missing musical choices.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any, Mapping

from .orchestration import (
    ConstraintSet,
    SongBrief,
    SourceMap,
    song_brief_from_dict,
    source_map_from_dict,
    validate_source_map_for_brief,
)


@dataclass(frozen=True)
class IntentCandidate:
    candidate_id: str
    brief: SongBrief
    source_map: SourceMap
    confidence: float
    explanation: str


@dataclass(frozen=True)
class IntentParseResult:
    candidates: tuple[IntentCandidate, ...]
    open_questions: tuple[str, ...]
    parser_version: str = "structured-intent-1.0"


def parse_intent_payload(payload: Mapping[str, Any]) -> IntentParseResult:
    """Validate one to four explicit candidate briefs; no NLP or defaults are inferred."""
    if not isinstance(payload, Mapping):
        raise ValueError("intent payload must be an object")
    allowed = {
        "title", "roles", "sections", "seed", "knowledge_version",
        "constraints", "schema_version", "mood", "tempo_preference", "tonic",
        "maqam", "vocal", "lyrics", "references", "arrangement_strictness",
        "candidates", "open_questions",
    }
    unknown = set(payload) - allowed
    if unknown:
        raise ValueError(f"unknown intent payload fields: {sorted(unknown)}")
    required = {"title", "roles", "sections", "seed", "knowledge_version", "candidates"}
    missing = required - set(payload)
    if missing:
        raise ValueError(f"intent payload is missing required fields: {sorted(missing)}")
    candidates_raw = payload["candidates"]
    if not isinstance(candidates_raw, (list, tuple)) or not 1 <= len(candidates_raw) <= 4:
        raise ValueError("intent payload must contain between one and four candidates")

    constraints_raw = payload.get("constraints", {})
    if not isinstance(constraints_raw, Mapping):
        raise ValueError("intent constraints must be an object")
    unknown_constraints = set(constraints_raw) - {"hard", "soft", "strictness"}
    if unknown_constraints:
        raise ValueError(f"unknown intent constraint fields: {sorted(unknown_constraints)}")
    constraints = ConstraintSet(
        hard=constraints_raw.get("hard", {}),
        soft=constraints_raw.get("soft", {}),
        strictness=constraints_raw.get("strictness", 0.5),
    )
    base = {
        "title": payload["title"],
        "roles": payload["roles"],
        "sections": payload["sections"],
        "seed": payload["seed"],
        "knowledge_version": payload["knowledge_version"],
        "constraints": {
            "hard": dict(constraints.hard),
            "soft": dict(constraints.soft),
            "strictness": constraints.strictness,
        },
        "schema_version": payload.get("schema_version", "1.0"),
        "mood": payload.get("mood", ()),
        "tempo_preference": payload.get("tempo_preference"),
        "tonic": payload.get("tonic"),
        "maqam": payload.get("maqam"),
        "vocal": payload.get("vocal"),
        "lyrics": payload.get("lyrics"),
        "references": payload.get("references", ()),
        "arrangement_strictness": payload.get("arrangement_strictness", 0.5),
    }

    candidates: list[IntentCandidate] = []
    seen: set[str] = set()
    for item in candidates_raw:
        if not isinstance(item, Mapping):
            raise ValueError("each intent candidate must be an object")
        required_candidate = {"candidate_id", "styles", "source_map", "confidence", "explanation"}
        allowed_candidate = required_candidate | {"style_weights"}
        extra = set(item) - allowed_candidate
        missing_candidate = required_candidate - set(item)
        if extra or missing_candidate:
            raise ValueError(
                f"candidate fields invalid; missing={sorted(missing_candidate)}, unknown={sorted(extra)}"
            )
        candidate_id = item["candidate_id"]
        if not isinstance(candidate_id, str) or not candidate_id.strip() or candidate_id in seen:
            raise ValueError("candidate IDs must be unique non-empty strings")
        seen.add(candidate_id)
        confidence = item["confidence"]
        if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not math.isfinite(confidence) or not 0 <= confidence <= 1:
            raise ValueError(f"candidate {candidate_id!r} confidence must be in [0, 1]")
        explanation = item["explanation"]
        if not isinstance(explanation, str) or not explanation.strip():
            raise ValueError(f"candidate {candidate_id!r} requires an explanation")
        styles = item["styles"]
        if not isinstance(styles, (list, tuple)) or not styles or any(not isinstance(style, str) or not style.strip() for style in styles):
            raise ValueError(f"candidate {candidate_id!r} requires explicit style IDs")
        style_weights = item.get("style_weights", {})
        if not isinstance(style_weights, Mapping):
            raise ValueError(f"candidate {candidate_id!r} style_weights must be an object")
        brief = song_brief_from_dict({
            **base, "styles": list(styles), "style_weights": dict(style_weights)
        })
        source_map_raw = item["source_map"]
        if not isinstance(source_map_raw, Mapping):
            raise ValueError(f"candidate {candidate_id!r} source_map must be an object")
        source_map = source_map_from_dict(source_map_raw)
        validate_source_map_for_brief(source_map, brief)
        selected_style_ids = {
            choice.style_id
            for choices in source_map.defaults.values()
            for choice in choices
        } | {
            choice.style_id
            for choices in source_map.overrides.values()
            for choice in choices
        }
        if not selected_style_ids.issubset(set(styles)):
            raise ValueError(
                f"candidate {candidate_id!r} source map uses styles absent from its styles list: "
                f"{sorted(selected_style_ids - set(styles))}"
            )
        candidates.append(IntentCandidate(
            candidate_id, brief, source_map, float(confidence), explanation
        ))

    questions = payload.get("open_questions", ())
    if not isinstance(questions, (list, tuple)) or any(not isinstance(item, str) or not item.strip() for item in questions):
        raise ValueError("open_questions must be a list of non-empty strings")
    return IntentParseResult(tuple(candidates), tuple(questions))


def select_intent_candidate(
    result: IntentParseResult,
    candidate_id: str,
) -> IntentCandidate:
    for candidate in result.candidates:
        if candidate.candidate_id == candidate_id:
            return candidate
    raise KeyError(f"unknown intent candidate {candidate_id!r}")
