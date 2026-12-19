"""Portable JSON project serialization for complete engine sessions and version trees."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

from .blend import BlendCompatibilityRule, BlendRuleBook
from .engine import EngineSession, restore_session, start_session
from .history import VersionNode, VersionTree
from .knowledge_index import KnowledgeIndex
from .orchestration import (
    CLOCK_FIELDS,
    ClockFieldDecision,
    Diagnostic,
    MasterClock,
    SectionMeterDecision,
    SongState,
    StageResult,
    song_brief_from_dict,
    song_brief_to_dict,
    source_map_from_dict,
    source_map_to_dict,
    validate_master_clock_values,
)


PROJECT_SCHEMA_VERSION = "1.0"


def _jsonable(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_jsonable(item) for item in value]
    if isinstance(value, (set, frozenset)):
        return sorted((_jsonable(item) for item in value), key=repr)
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    raise TypeError(f"project contains non-JSON value {type(value).__name__}")


def _diagnostic_to_dict(item: Diagnostic) -> dict[str, Any]:
    return {
        "code": item.code,
        "message": item.message,
        "severity": item.severity,
        "path": item.path,
    }


def _diagnostic_from_dict(data: Mapping[str, Any]) -> Diagnostic:
    allowed = {"code", "message", "severity", "path"}
    if set(data) - allowed or not {"code", "message"}.issubset(data):
        raise ValueError("invalid project diagnostic fields")
    return Diagnostic(
        str(data["code"]), str(data["message"]),
        str(data.get("severity", "warning")), data.get("path"),
    )


def _clock_to_dict(clock: MasterClock | None) -> dict[str, Any] | None:
    if clock is None:
        return None
    return {
        "decisions": {
            name: {
                "field": decision.field,
                "value": _jsonable(decision.value),
                "owner": decision.owner,
                "contenders": list(decision.contenders),
                "conflict": decision.conflict,
            }
            for name, decision in clock.decisions.items()
        },
        "diagnostics": [_diagnostic_to_dict(item) for item in clock.diagnostics],
        "section_meters": {
            name: {
                "section": decision.section,
                "meter": list(decision.meter),
                "owner": decision.owner,
                "locked": decision.locked,
                "contenders": list(decision.contenders),
            }
            for name, decision in clock.section_meters.items()
        },
    }


def _clock_from_dict(data: Mapping[str, Any] | None) -> MasterClock | None:
    if data is None:
        return None
    if not isinstance(data, Mapping) or set(data) - {"decisions", "diagnostics", "section_meters"}:
        raise ValueError("invalid master-clock project object")
    decisions_raw = data.get("decisions", {})
    meters_raw = data.get("section_meters", {})
    if not isinstance(decisions_raw, Mapping) or not isinstance(meters_raw, Mapping):
        raise ValueError("master-clock decisions and section_meters must be objects")
    decisions: dict[str, ClockFieldDecision] = {}
    if set(decisions_raw) - set(CLOCK_FIELDS):
        raise ValueError("project clock contains unknown master-clock fields")
    for name, item in decisions_raw.items():
        if not isinstance(item, Mapping) or set(item) - {"field", "value", "owner", "contenders", "conflict"}:
            raise ValueError("clock field decision has invalid fields")
        if not isinstance(item.get("owner"), str) or not item["owner"].strip():
            raise ValueError("clock decision owner is required")
        if type(item.get("conflict", False)) is not bool:
            raise ValueError("clock decision conflict must be a boolean")
        contenders = item.get("contenders", ())
        if not isinstance(contenders, (list, tuple)) or any(not isinstance(value, str) or not value.strip() for value in contenders):
            raise ValueError("clock decision contenders must be non-empty source IDs")
        value = item.get("value")
        if name == "meter" and isinstance(value, list):
            value = tuple(value)
        decisions[name] = ClockFieldDecision(
            str(item.get("field", name)), value, item["owner"],
            tuple(contenders), item.get("conflict", False),
        )
        if decisions[name].field != name:
            raise ValueError("clock decision field key does not match its field")
    section_meters: dict[str, SectionMeterDecision] = {}
    for name, item in meters_raw.items():
        if not isinstance(item, Mapping):
            raise ValueError("section meter decision must be an object")
        if set(item) - {"section", "meter", "owner", "locked", "contenders"}:
            raise ValueError("section meter decision has unknown fields")
        meter = item.get("meter")
        if isinstance(meter, list):
            meter = tuple(meter)
        validate_master_clock_values(MasterClock({"meter": ClockFieldDecision("meter", meter, "project", (), False)}))
        if type(item.get("locked", False)) is not bool:
            raise ValueError("section meter locked must be a boolean")
        owner = item.get("owner")
        if not isinstance(owner, str) or not owner.strip():
            raise ValueError("section meter owner is required")
        contenders = item.get("contenders", ())
        if not isinstance(contenders, (list, tuple)) or any(not isinstance(value, str) or not value.strip() for value in contenders):
            raise ValueError("section meter contenders must be non-empty source IDs")
        section = item.get("section", name)
        if section != name:
            raise ValueError("section meter key does not match its section")
        section_meters[name] = SectionMeterDecision(
            section, meter, owner, item.get("locked", False), tuple(contenders),
        )
    diagnostics = tuple(_diagnostic_from_dict(item) for item in data.get("diagnostics", ()))
    clock = MasterClock(decisions, diagnostics, section_meters)
    validate_master_clock_values(clock)
    return clock


def _state_to_dict(state: SongState) -> dict[str, Any]:
    return {
        "state_id": state.state_id,
        "brief": song_brief_to_dict(state.brief),
        "source_map": source_map_to_dict(state.source_map),
        "master_clock": _clock_to_dict(state.master_clock),
        "stage_results": [
            {
                "stage": item.stage,
                "input_state_id": item.input_state_id,
                "output_state_id": item.output_state_id,
                "payload": _jsonable(item.payload),
                "diagnostics": [_diagnostic_to_dict(diagnostic) for diagnostic in item.diagnostics],
                "seed": item.seed,
                "scope": item.scope,
            }
            for item in state.stage_results
        ],
        "locked_scopes": sorted(state.locked_scopes),
        "parent_state_id": state.parent_state_id,
    }


def _state_from_dict(data: Mapping[str, Any]) -> SongState:
    allowed = {
        "state_id", "brief", "source_map", "master_clock", "stage_results",
        "locked_scopes", "parent_state_id",
    }
    if set(data) - allowed or not {"state_id", "brief", "source_map"}.issubset(data):
        raise ValueError("invalid project state fields")
    stage_results = []
    for item in data.get("stage_results", ()):
        if not isinstance(item, Mapping):
            raise ValueError("stage result must be an object")
        allowed_stage_fields = {
            "stage", "input_state_id", "output_state_id", "payload",
            "diagnostics", "seed", "scope",
        }
        required_stage_fields = {"stage", "input_state_id", "output_state_id", "payload"}
        if set(item) - allowed_stage_fields or not required_stage_fields.issubset(item):
            raise ValueError("stage result has invalid fields")
        stage_results.append(StageResult(
            stage=str(item.get("stage", "")),
            input_state_id=str(item.get("input_state_id", "")),
            output_state_id=str(item.get("output_state_id", "")),
            payload=item.get("payload", {}),
            diagnostics=tuple(_diagnostic_from_dict(d) for d in item.get("diagnostics", ())),
            seed=item.get("seed", 0),
            scope=item.get("scope", "song"),
        ))
    return SongState(
        state_id=str(data["state_id"]),
        brief=song_brief_from_dict(data["brief"]),
        source_map=source_map_from_dict(data["source_map"]),
        master_clock=_clock_from_dict(data.get("master_clock")),
        stage_results=tuple(stage_results),
        locked_scopes=frozenset(data.get("locked_scopes", ())),
        parent_state_id=data.get("parent_state_id"),
    )


def project_to_dict(session: EngineSession) -> dict[str, Any]:
    """Serialize source decisions, state snapshots, clock, stage outputs and undo branches."""
    return {
        "project_schema_version": PROJECT_SCHEMA_VERSION,
        "require_production": session.require_production,
        "blend_rulebook": [
            {
                "style_a": rule.style_a,
                "style_b": rule.style_b,
                "compatibility": rule.compatibility,
                "allowed": rule.allowed,
                "review_status": rule.review_status,
                "provenance_id": rule.provenance_id,
            }
            for rule in session.blend_rulebook.rules
        ],
        "history": {
            "root_state_id": session.history.root_state_id,
            "active_state_id": session.history.active_state_id,
            "nodes": [
                {
                    "state_id": node.state_id,
                    "parent_id": node.parent_id,
                    "operation": node.operation,
                    "explanation": node.explanation,
                    "children": list(node.children),
                }
                for node in session.history.nodes.values()
            ],
            "snapshots": [
                _state_to_dict(state) for state in session.history.snapshots.values()
            ],
        },
    }


def project_to_json(session: EngineSession, *, indent: int = 2) -> str:
    return json.dumps(
        project_to_dict(session), ensure_ascii=False, sort_keys=True,
        indent=indent, allow_nan=False,
    )


def project_from_dict(
    data: Mapping[str, Any],
    knowledge_index: KnowledgeIndex,
) -> EngineSession:
    """Restore a project and re-run all source, role, scale and blend gates."""
    if not isinstance(data, Mapping):
        raise ValueError("project must be an object")
    allowed = {"project_schema_version", "require_production", "blend_rulebook", "history"}
    if set(data) - allowed:
        raise ValueError(f"unknown project fields: {sorted(set(data) - allowed)}")
    if data.get("project_schema_version") != PROJECT_SCHEMA_VERSION:
        raise ValueError("unsupported project schema version")
    require_production = data.get("require_production", True)
    if type(require_production) is not bool:
        raise ValueError("require_production must be a boolean")

    rules_raw = data.get("blend_rulebook", ())
    if not isinstance(rules_raw, (list, tuple)):
        raise ValueError("blend_rulebook must be an array")
    rules_list = []
    for item in rules_raw:
        if not isinstance(item, Mapping) or set(item) != {
            "style_a", "style_b", "compatibility", "allowed", "review_status", "provenance_id"
        }:
            raise ValueError("blend rule project record has invalid fields")
        rules_list.append(BlendCompatibilityRule(
            style_a=item["style_a"],
            style_b=item["style_b"],
            compatibility=item["compatibility"],
            allowed=item["allowed"],
            review_status=item["review_status"],
            provenance_id=item["provenance_id"],
        ))
    rules = tuple(rules_list)
    rulebook = BlendRuleBook(rules)

    history_raw = data.get("history")
    if not isinstance(history_raw, Mapping):
        raise ValueError("project history must be an object")
    if set(history_raw) - {"root_state_id", "active_state_id", "nodes", "snapshots"}:
        raise ValueError("unknown project history fields")
    nodes_raw = history_raw.get("nodes", ())
    snapshots_raw = history_raw.get("snapshots", ())
    if not isinstance(nodes_raw, (list, tuple)) or not isinstance(snapshots_raw, (list, tuple)):
        raise ValueError("history nodes and snapshots must be arrays")
    nodes: dict[str, VersionNode] = {}
    for item in nodes_raw:
        if not isinstance(item, Mapping):
            raise ValueError("version node must be an object")
        if set(item) != {"state_id", "parent_id", "operation", "explanation", "children"}:
            raise ValueError("version node has invalid fields")
        if not all(isinstance(item[key], str) and item[key].strip() for key in ("state_id", "operation", "explanation")):
            raise ValueError("version node identity, operation and explanation are required")
        children = item["children"]
        if not isinstance(children, (list, tuple)) or any(not isinstance(child, str) or not child.strip() for child in children):
            raise ValueError("version node children must be state IDs")
        node = VersionNode(
            item["state_id"], item.get("parent_id"),
            item["operation"], item["explanation"], tuple(children),
        )
        if node.state_id in nodes:
            raise ValueError("duplicate version node ID")
        nodes[node.state_id] = node
    snapshots: dict[str, SongState] = {}
    for item in snapshots_raw:
        if not isinstance(item, Mapping):
            raise ValueError("state snapshot must be an object")
        state = _state_from_dict(item)
        if state.state_id in snapshots:
            raise ValueError("duplicate state snapshot ID")
        snapshots[state.state_id] = state
    tree = VersionTree(
        str(history_raw.get("root_state_id", "")),
        str(history_raw.get("active_state_id", "")),
        nodes,
        snapshots,
    )
    _validate_history_tree(tree)
    for state in tree.snapshots.values():
        # Validate every saved branch, not only the active snapshot.
        start_session(
            state.brief, state.source_map, knowledge_index,
            blend_rulebook=rulebook,
            master_clock=state.master_clock,
            require_production=require_production,
        )
    return restore_session(
        tree, knowledge_index,
        blend_rulebook=rulebook,
        require_production=require_production,
    )


def _validate_history_tree(tree: VersionTree) -> None:
    root = tree.nodes[tree.root_state_id]
    if root.parent_id is not None or tree.snapshots[tree.root_state_id].parent_state_id is not None:
        raise ValueError("version tree root must not have a parent")
    for state_id, node in tree.nodes.items():
        state = tree.snapshots[state_id]
        if state.parent_state_id != node.parent_id:
            raise ValueError(f"state/node parent mismatch for {state_id!r}")
        if node.parent_id is not None:
            if node.parent_id not in tree.nodes or state_id not in tree.nodes[node.parent_id].children:
                raise ValueError(f"broken parent-child link for {state_id!r}")
        for child_id in node.children:
            if child_id not in tree.nodes or tree.nodes[child_id].parent_id != state_id:
                raise ValueError(f"broken child link from {state_id!r} to {child_id!r}")
    visited: set[str] = set()
    stack = [tree.root_state_id]
    while stack:
        current = stack.pop()
        if current in visited:
            raise ValueError("version tree contains a cycle or duplicate child path")
        visited.add(current)
        stack.extend(tree.nodes[current].children)
    if visited != set(tree.nodes):
        raise ValueError("version tree contains unreachable snapshots")


def project_from_json(text: str, knowledge_index: KnowledgeIndex) -> EngineSession:
    if not isinstance(text, str):
        raise ValueError("project JSON input must be text")
    try:
        data = json.loads(text)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid project JSON") from exc
    return project_from_dict(data, knowledge_index)



def save_project(session: EngineSession, path: str | Path) -> Path:
    """Write a portable UTF-8 JSON project file to an explicit destination."""
    destination = Path(path)
    destination.write_text(project_to_json(session), encoding="utf-8")
    return destination


def load_project(path: str | Path, knowledge_index: KnowledgeIndex) -> EngineSession:
    """Load a project and revalidate it against the supplied current knowledge index."""
    source = Path(path)
    return project_from_json(source.read_text(encoding="utf-8"), knowledge_index)
