import unittest

from maqam_stream.history import (
    active_state,
    checkout_version,
    commit_version,
    create_version_tree,
    explain_version_tree,
    redo_version,
    undo_version,
)
from maqam_stream.orchestration import SongBrief, SongState, SourceChoice, SourceMap
from maqam_stream.pipeline import execute_stage


class VersionHistoryTests(unittest.TestCase):
    def root_state(self):
        brief = SongBrief("History", (), ("melody",), ("verse",), 3, "v1")
        source_map = SourceMap(defaults={"melody": (SourceChoice("style"),)})
        return SongState("root", brief, source_map)

    def test_commit_undo_redo_restores_exact_state_snapshot(self):
        root = self.root_state()
        tree = create_version_tree(root)
        child = execute_stage(root, "melody", lambda *_: {"notes": [60, 62]}, scope="verse")
        tree = commit_version(tree, child, operation="generate_melody", explanation="Generated verse melody")
        self.assertEqual(active_state(tree), child)
        tree = undo_version(tree)
        self.assertEqual(active_state(tree), root)
        tree = redo_version(tree)
        self.assertEqual(active_state(tree), child)

    def test_new_commit_after_undo_creates_a_branch_not_a_replacement(self):
        root = self.root_state()
        tree = create_version_tree(root)
        first = execute_stage(root, "melody", lambda *_: {"notes": [60]}, scope="verse")
        tree = commit_version(tree, first, operation="first", explanation="First take")
        tree = undo_version(tree)
        second = execute_stage(active_state(tree), "melody", lambda *_: {"notes": [62]}, scope="verse", reroll_index=1)
        tree = commit_version(tree, second, operation="reroll", explanation="Alternative take")
        root_node = tree.nodes["root"]
        self.assertEqual(set(root_node.children), {first.state_id, second.state_id})
        self.assertEqual(active_state(tree), second)

    def test_redo_requires_explicit_branch_when_multiple_children_exist(self):
        root = self.root_state()
        tree = create_version_tree(root)
        first = execute_stage(root, "melody", lambda *_: {"n": 1}, scope="verse")
        tree = commit_version(tree, first, operation="first", explanation="First")
        tree = undo_version(tree)
        second = execute_stage(active_state(tree), "melody", lambda *_: {"n": 2}, scope="verse", reroll_index=2)
        tree = commit_version(tree, second, operation="second", explanation="Second")
        tree = undo_version(tree)
        with self.assertRaisesRegex(ValueError, "multiple redo branches"):
            redo_version(tree)
        self.assertEqual(active_state(redo_version(tree, first.state_id)), first)
        self.assertEqual(active_state(redo_version(tree, second.state_id)), second)

    def test_checkout_can_restore_any_known_branch(self):
        root = self.root_state()
        tree = create_version_tree(root)
        child = execute_stage(root, "melody", lambda *_: {"n": 1}, scope="verse")
        tree = commit_version(tree, child, operation="generate", explanation="Generated")
        self.assertEqual(active_state(checkout_version(tree, "root")), root)
        self.assertEqual(active_state(checkout_version(tree, child.state_id)), child)

    def test_root_cannot_undo_and_leaf_cannot_redo(self):
        tree = create_version_tree(self.root_state())
        with self.assertRaisesRegex(ValueError, "already at root"):
            undo_version(tree)
        with self.assertRaisesRegex(ValueError, "no child"):
            redo_version(tree)

    def test_version_tree_rejects_child_with_wrong_parent(self):
        root = self.root_state()
        tree = create_version_tree(root)
        other = SongState("orphan", root.brief, root.source_map, parent_state_id="missing")
        with self.assertRaisesRegex(ValueError, "must match active state"):
            commit_version(tree, other, operation="orphan", explanation="Bad lineage")

    def test_explain_report_contains_version_tree(self):
        root = self.root_state()
        tree = create_version_tree(root)
        child = execute_stage(root, "structure", lambda *_: {"bars": 16}, scope="song")
        tree = commit_version(tree, child, operation="plan_structure", explanation="Structure planned")
        report = explain_version_tree(tree)
        self.assertEqual(report["active_state_id"], child.state_id)
        self.assertEqual(report["nodes"][0]["children"], [child.state_id])


if __name__ == "__main__":
    unittest.main()
