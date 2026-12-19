"""Immutable state snapshots and branch-aware undo/redo history."""
from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping

from .orchestration import SongState


@dataclass(frozen=True)
class VersionNode:
    state_id: str
    parent_id: str | None
    operation: str
    explanation: str
    children: tuple[str, ...] = ()


@dataclass(frozen=True)
class VersionTree:
    root_state_id: str
    active_state_id: str
    nodes: Mapping[str, VersionNode]
    snapshots: Mapping[str, SongState]

    def __post_init__(self) -> None:
        nodes = dict(self.nodes)
        snapshots = dict(self.snapshots)
        if self.root_state_id not in nodes or self.active_state_id not in nodes:
            raise ValueError("version tree root and active IDs must exist")
        if set(nodes) != set(snapshots):
            raise ValueError("every version node must have exactly one state snapshot")
        object.__setattr__(self, "nodes", MappingProxyType(nodes))
        object.__setattr__(self, "snapshots", MappingProxyType(snapshots))


def create_version_tree(root_state: SongState, explanation: str = "Initial song state") -> VersionTree:
    if not explanation.strip():
        raise ValueError("root explanation is required")
    node = VersionNode(root_state.state_id, None, "create", explanation)
    return VersionTree(
        root_state_id=root_state.state_id,
        active_state_id=root_state.state_id,
        nodes={root_state.state_id: node},
        snapshots={root_state.state_id: root_state},
    )


def commit_version(
    tree: VersionTree,
    state: SongState,
    *,
    operation: str,
    explanation: str,
) -> VersionTree:
    """Commit a child snapshot; committing after undo creates a new branch."""
    if not operation.strip() or not explanation.strip():
        raise ValueError("version operation and explanation are required")
    if state.state_id in tree.nodes:
        raise ValueError(f"state {state.state_id!r} already exists in version tree")
    if state.parent_state_id != tree.active_state_id:
        raise ValueError(
            f"new state parent {state.parent_state_id!r} must match active state "
            f"{tree.active_state_id!r}"
        )
    parent = tree.nodes[tree.active_state_id]
    nodes = dict(tree.nodes)
    nodes[parent.state_id] = VersionNode(
        parent.state_id, parent.parent_id, parent.operation, parent.explanation,
        (*parent.children, state.state_id),
    )
    nodes[state.state_id] = VersionNode(
        state.state_id, parent.state_id, operation, explanation, (),
    )
    snapshots = dict(tree.snapshots)
    snapshots[state.state_id] = state
    return VersionTree(tree.root_state_id, state.state_id, nodes, snapshots)


def undo_version(tree: VersionTree) -> VersionTree:
    active = tree.nodes[tree.active_state_id]
    if active.parent_id is None:
        raise ValueError("already at root; no earlier state to undo")
    return VersionTree(tree.root_state_id, active.parent_id, tree.nodes, tree.snapshots)


def redo_version(tree: VersionTree, child_state_id: str | None = None) -> VersionTree:
    active = tree.nodes[tree.active_state_id]
    if not active.children:
        raise ValueError("no child version to redo")
    if child_state_id is None:
        if len(active.children) != 1:
            raise ValueError("multiple redo branches exist; specify child_state_id")
        child_state_id = active.children[0]
    if child_state_id not in active.children:
        raise ValueError(f"{child_state_id!r} is not a direct child of the active state")
    return VersionTree(tree.root_state_id, child_state_id, tree.nodes, tree.snapshots)


def checkout_version(tree: VersionTree, state_id: str) -> VersionTree:
    if state_id not in tree.nodes:
        raise KeyError(f"unknown state version {state_id!r}")
    return VersionTree(tree.root_state_id, state_id, tree.nodes, tree.snapshots)


def active_state(tree: VersionTree) -> SongState:
    return tree.snapshots[tree.active_state_id]


def explain_version_tree(tree: VersionTree) -> dict[str, object]:
    return {
        "root_state_id": tree.root_state_id,
        "active_state_id": tree.active_state_id,
        "nodes": [
            {
                "state_id": node.state_id,
                "parent_id": node.parent_id,
                "operation": node.operation,
                "explanation": node.explanation,
                "children": list(node.children),
            }
            for node in tree.nodes.values()
        ],
    }
