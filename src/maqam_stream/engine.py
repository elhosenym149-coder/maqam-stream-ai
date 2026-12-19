"""Integrated composition session: knowledge gates, blending, stages and history."""
from __future__ import annotations

from dataclasses import dataclass, replace
import hashlib
import json
from typing import Any, Callable, Mapping

from .blend import BlendCellResolution, BlendRuleBook, resolve_style_blend
from .history import (
    VersionTree,
    checkout_version,
    commit_version,
    create_version_tree,
    redo_version,
    undo_version,
)
from .knowledge_index import KnowledgeIndex
from .orchestration import (
    MasterClock,
    SongBrief,
    SongState,
    SourceMap,
    SourceMapKnowledgeBinding,
    resolve_source_map_knowledge,
    song_brief_to_dict,
    source_map_to_dict,
    validate_source_map_for_brief,
)
from .pipeline import StageFunction, execute_stage
from .role_profiles import RoleProfile, extract_role_profile
from .scale import ScaleDefinition, adapt_scale_definition


@dataclass(frozen=True)
class BoundRoleProfile:
    section: str
    role: str
    style_id: str
    take: str
    mixture_weight: float
    influence_strength: float
    profile: RoleProfile


@dataclass(frozen=True)
class EngineSession:
    state: SongState
    history: VersionTree
    source_bindings: tuple[SourceMapKnowledgeBinding, ...]
    role_profiles: tuple[BoundRoleProfile, ...]
    scale_definition: ScaleDefinition | None
    blend_cells: tuple[BlendCellResolution, ...]
    diagnostics: tuple[Any, ...]
    require_production: bool
    blend_rulebook: BlendRuleBook


def _jsonable(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _jsonable(item) for key, item in sorted(value.items(), key=lambda pair: str(pair[0]))}
    if isinstance(value, (tuple, list)):
        return [_jsonable(item) for item in value]
    if isinstance(value, (set, frozenset)):
        return sorted((_jsonable(item) for item in value), key=repr)
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    raise TypeError(f"session identity contains unsupported value: {type(value).__name__}")


def _clock_payload(clock: MasterClock | None) -> Any:
    if clock is None:
        return None
    return {
        "decisions": {
            name: {
                "value": decision.value,
                "owner": decision.owner,
                "contenders": decision.contenders,
                "conflict": decision.conflict,
            }
            for name, decision in clock.decisions.items()
        },
        "section_meters": {
            name: {
                "meter": decision.meter,
                "owner": decision.owner,
                "locked": decision.locked,
                "contenders": decision.contenders,
            }
            for name, decision in clock.section_meters.items()
        },
    }


def _state_id(brief: SongBrief, source_map: SourceMap, clock: MasterClock | None, parent: str | None, operation: str) -> str:
    material = {
        "brief": song_brief_to_dict(brief),
        "source_map": source_map_to_dict(source_map),
        "clock": _clock_payload(clock),
        "parent": parent,
        "operation": operation,
    }
    encoded = json.dumps(_jsonable(material), ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _inspect_sources(
    brief: SongBrief,
    source_map: SourceMap,
    knowledge_index: KnowledgeIndex,
    rulebook: BlendRuleBook,
    require_production: bool,
):
    validate_source_map_for_brief(source_map, brief)
    binding = resolve_source_map_knowledge(
        source_map, brief, knowledge_index, require_production=require_production
    )
    role_profiles: list[BoundRoleProfile] = []
    for item in binding.bindings:
        resolution = knowledge_index.lookup_knowledge_id(
            item.knowledge_id, include_research=not require_production
        )
        if resolution.record is None:
            raise ValueError(
                f"cannot resolve exact knowledge envelope {item.knowledge_id!r}: {resolution.status}"
            )
        profile = extract_role_profile(
            resolution.record, item.role, take=item.take,
            require_production=require_production,
        )
        role_profiles.append(BoundRoleProfile(
            section=item.section,
            role=item.role,
            style_id=item.style_id,
            take=item.take,
            mixture_weight=item.mixture_weight,
            influence_strength=item.influence_strength,
            profile=profile,
        ))
    scale_definition = None
    if brief.maqam is not None:
        scale_resolution = knowledge_index.lookup(
            "maqam", brief.maqam, include_research=not require_production
        )
        if scale_resolution.record is None:
            raise ValueError(
                f"cannot bind requested maqam/scale {brief.maqam!r}: {scale_resolution.status}"
            )
        scale_definition = adapt_scale_definition(
            scale_resolution.record, require_production=require_production
        )
    blend = resolve_style_blend(
        source_map,
        brief,
        rulebook,
        require_complete_rules=require_production,
        require_reviewed_rules=require_production,
    )
    diagnostics = (*binding.diagnostics, *(item for cell in blend for item in cell.diagnostics))
    return binding.bindings, tuple(role_profiles), scale_definition, blend, diagnostics


def start_session(
    brief: SongBrief,
    source_map: SourceMap,
    knowledge_index: KnowledgeIndex,
    *,
    blend_rulebook: BlendRuleBook | None = None,
    master_clock: MasterClock | None = None,
    require_production: bool = True,
) -> EngineSession:
    """Create a session only after source eligibility and style-blend checks."""
    rulebook = blend_rulebook or BlendRuleBook(())
    bindings, role_profiles, scale_definition, blend, diagnostics = _inspect_sources(
        brief, source_map, knowledge_index, rulebook, require_production
    )
    state_id = _state_id(brief, source_map, master_clock, None, "create")
    state = SongState(state_id, brief, source_map, master_clock=master_clock)
    return EngineSession(
        state=state,
        history=create_version_tree(state),
        source_bindings=bindings,
        role_profiles=role_profiles,
        scale_definition=scale_definition,
        blend_cells=blend,
        diagnostics=diagnostics,
        require_production=require_production,
        blend_rulebook=rulebook,
    )


def run_engine_stage(
    session: EngineSession,
    stage: str,
    transform: StageFunction,
    *,
    scope: str,
    reroll_index: int = 0,
) -> EngineSession:
    state = execute_stage(
        session.state, stage, transform, scope=scope, reroll_index=reroll_index
    )
    history = commit_version(
        session.history,
        state,
        operation=f"stage:{stage}",
        explanation=f"Executed stage {stage!r} for scope {scope!r}.",
    )
    return replace(session, state=state, history=history)


def apply_source_map_remix(
    session: EngineSession,
    knowledge_index: KnowledgeIndex,
    transform: Callable[[SourceMap, SongBrief], SourceMap],
    *,
    operation: str,
    explanation: str,
    scope: str,
    blend_rulebook: BlendRuleBook | None = None,
) -> EngineSession:
    """Apply a remix atomically, re-check knowledge gates, and invalidate stale stages."""
    if scope in session.state.locked_scopes or "*" in session.state.locked_scopes:
        raise ValueError(f"scope {scope!r} is locked and cannot be remixed")
    new_map = transform(session.state.source_map, session.state.brief)
    if not isinstance(new_map, SourceMap):
        raise TypeError("remix transform must return a SourceMap")
    rulebook = blend_rulebook or session.blend_rulebook
    bindings, role_profiles, scale_definition, blend, diagnostics = _inspect_sources(
        session.state.brief,
        new_map,
        knowledge_index,
        rulebook,
        session.require_production,
    )
    new_id = _state_id(
        session.state.brief, new_map, session.state.master_clock,
        session.state.state_id, operation,
    )
    new_state = replace(
        session.state,
        state_id=new_id,
        source_map=new_map,
        stage_results=(),
        parent_state_id=session.state.state_id,
    )
    history = commit_version(
        session.history, new_state, operation=operation, explanation=explanation
    )
    return EngineSession(
        state=new_state,
        history=history,
        source_bindings=bindings,
        role_profiles=role_profiles,
        scale_definition=scale_definition,
        blend_cells=blend,
        diagnostics=diagnostics,
        require_production=session.require_production,
        blend_rulebook=rulebook,
    )


def undo_session(
    session: EngineSession,
    knowledge_index: KnowledgeIndex,
    *,
    blend_rulebook: BlendRuleBook | None = None,
) -> EngineSession:
    history = undo_version(session.history)
    state = history.snapshots[history.active_state_id]
    bindings, role_profiles, scale_definition, blend, diagnostics = _inspect_sources(
        state.brief, state.source_map, knowledge_index,
        blend_rulebook or session.blend_rulebook, session.require_production,
    )
    return EngineSession(state, history, bindings, role_profiles, scale_definition, blend, diagnostics, session.require_production, blend_rulebook or session.blend_rulebook)


def redo_session(
    session: EngineSession,
    knowledge_index: KnowledgeIndex,
    *,
    child_state_id: str | None = None,
    blend_rulebook: BlendRuleBook | None = None,
) -> EngineSession:
    history = redo_version(session.history, child_state_id)
    state = history.snapshots[history.active_state_id]
    rulebook = blend_rulebook or session.blend_rulebook
    bindings, role_profiles, scale_definition, blend, diagnostics = _inspect_sources(
        state.brief, state.source_map, knowledge_index,
        rulebook, session.require_production,
    )
    return EngineSession(state, history, bindings, role_profiles, scale_definition, blend, diagnostics, session.require_production, rulebook)


def checkout_session(
    session: EngineSession,
    knowledge_index: KnowledgeIndex,
    state_id: str,
    *,
    blend_rulebook: BlendRuleBook | None = None,
) -> EngineSession:
    history = checkout_version(session.history, state_id)
    state = history.snapshots[state_id]
    rulebook = blend_rulebook or session.blend_rulebook
    bindings, role_profiles, scale_definition, blend, diagnostics = _inspect_sources(
        state.brief, state.source_map, knowledge_index,
        rulebook, session.require_production,
    )
    return EngineSession(state, history, bindings, role_profiles, scale_definition, blend, diagnostics, session.require_production, rulebook)



def restore_session(
    history: VersionTree,
    knowledge_index: KnowledgeIndex,
    *,
    blend_rulebook: BlendRuleBook | None = None,
    require_production: bool = True,
) -> EngineSession:
    """Rebuild all derived knowledge/role/scale/blend bindings from an active snapshot."""
    state = history.snapshots[history.active_state_id]
    rulebook = blend_rulebook or BlendRuleBook(())
    bindings, role_profiles, scale_definition, blend, diagnostics = _inspect_sources(
        state.brief, state.source_map, knowledge_index, rulebook, require_production
    )
    return EngineSession(
        state=state,
        history=history,
        source_bindings=bindings,
        role_profiles=role_profiles,
        scale_definition=scale_definition,
        blend_cells=blend,
        diagnostics=diagnostics,
        require_production=require_production,
        blend_rulebook=rulebook,
    )
