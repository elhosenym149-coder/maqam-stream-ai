"""Deterministic, immutable stage execution for composition orchestration.

Stages are pure transformations: they receive a SongState and a deterministic
stage seed, then return a JSON-like payload. State changes are committed only
after the stage returns successfully. This module does not generate musical
content by itself; it coordinates typed engines without inventing semantics.
"""
from __future__ import annotations

from dataclasses import replace
import hashlib
import json
from typing import Any, Callable, Mapping

from .orchestration import Diagnostic, SongState, StageResult


StageFunction = Callable[[SongState, int], Mapping[str, Any]]


def _jsonable(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _jsonable(item) for key, item in sorted(value.items(), key=lambda pair: str(pair[0]))}
    if isinstance(value, (tuple, list)):
        return [_jsonable(item) for item in value]
    if isinstance(value, (set, frozenset)):
        return sorted((_jsonable(item) for item in value), key=repr)
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    raise TypeError(f"stage payload contains non-serializable value: {type(value).__name__}")


def _digest(value: Any) -> str:
    encoded = json.dumps(_jsonable(value), ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def stage_seed(state: SongState, stage: str, reroll_index: int = 0) -> int:
    """Derive a stable 64-bit seed from brief, state, stage and reroll index."""
    if type(reroll_index) is not int or reroll_index < 0:
        raise ValueError("reroll_index must be a non-negative integer")
    material = f"{state.brief.seed}:{state.state_id}:{stage}:{reroll_index}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(material).digest()[:8], "big")


def execute_stage(
    state: SongState,
    stage: str,
    transform: StageFunction,
    *,
    scope: str,
    reroll_index: int = 0,
) -> SongState:
    """Execute one pure stage and atomically return a child state.

    A locked scope is immutable. A failed transform or invalid payload leaves the
    input state untouched. Stage names and scopes are explicit for explainability.
    """
    if not isinstance(stage, str) or not stage.strip():
        raise ValueError("stage name is required")
    if not isinstance(scope, str) or not scope.strip():
        raise ValueError("stage scope is required")
    if scope in state.locked_scopes or "*" in state.locked_scopes:
        raise ValueError(f"scope {scope!r} is locked and cannot be regenerated")
    seed = stage_seed(state, stage, reroll_index)
    payload = transform(state, seed)
    if not isinstance(payload, Mapping):
        raise TypeError("stage transform must return a mapping payload")
    # Validate JSON compatibility before constructing a child state.
    normalized = _jsonable(payload)
    output_state_id = _digest({
        "parent": state.state_id,
        "stage": stage,
        "scope": scope,
        "seed": seed,
        "payload": normalized,
    })
    result = StageResult(
        stage=stage,
        input_state_id=state.state_id,
        output_state_id=output_state_id,
        payload=normalized,
        diagnostics=(),
        seed=seed,
        scope=scope,
    )
    return replace(
        state,
        state_id=output_state_id,
        stage_results=(*state.stage_results, result),
        parent_state_id=state.state_id,
    )


def lock_scope(state: SongState, scope: str) -> SongState:
    """Return a new state with one scope locked; the prior state remains intact."""
    if not isinstance(scope, str) or not scope.strip():
        raise ValueError("lock scope must be a non-empty string")
    if scope in state.locked_scopes:
        return state
    new_id = _digest({"parent": state.state_id, "lock": scope})
    return replace(
        state,
        state_id=new_id,
        locked_scopes=frozenset((*state.locked_scopes, scope)),
        parent_state_id=state.state_id,
    )


def unlock_scope(state: SongState, scope: str) -> SongState:
    """Return a new state with one lock removed; no generated content is changed."""
    if scope not in state.locked_scopes:
        return state
    remaining = frozenset(item for item in state.locked_scopes if item != scope)
    new_id = _digest({"parent": state.state_id, "unlock": scope})
    return replace(
        state,
        state_id=new_id,
        locked_scopes=remaining,
        parent_state_id=state.state_id,
    )


def explain_state(state: SongState) -> dict[str, Any]:
    """Produce a stable, machine-readable explanation of state lineage and stages."""
    return {
        "state_id": state.state_id,
        "parent_state_id": state.parent_state_id,
        "knowledge_version": state.brief.knowledge_version,
        "brief_seed": state.brief.seed,
        "locked_scopes": sorted(state.locked_scopes),
        "stages": [
            {
                "stage": item.stage,
                "input_state_id": item.input_state_id,
                "output_state_id": item.output_state_id,
                "seed": item.seed,
                "payload": _jsonable(item.payload),
                "diagnostics": [
                    {"code": d.code, "message": d.message, "severity": d.severity, "path": d.path}
                    for d in item.diagnostics
                ],
            }
            for item in state.stage_results
        ],
    }
