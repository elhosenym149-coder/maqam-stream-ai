import unittest

from maqam_stream.orchestration import SongBrief, SourceChoice, SourceMap
from maqam_stream.pipeline import execute_stage, explain_state, lock_scope, stage_seed, unlock_scope


class PipelineTests(unittest.TestCase):
    def state(self):
        brief = SongBrief(
            title="Pipeline fixture",
            styles=("fixture",),
            roles=("melody",),
            sections=("verse",),
            seed=17,
            knowledge_version="fixture-v1",
        )
        source_map = SourceMap(defaults={"melody": (SourceChoice("fixture"),)})
        from maqam_stream.orchestration import SongState
        return SongState("root-state", brief, source_map)

    def test_stage_execution_is_deterministic_and_tracks_lineage(self):
        state = self.state()
        transform = lambda current, seed: {"notes": [60, 62, 64], "seed": seed}
        first = execute_stage(state, "melody", transform, scope="verse.melody")
        second = execute_stage(state, "melody", transform, scope="verse.melody")
        self.assertEqual(first.state_id, second.state_id)
        self.assertEqual(first.stage_results, second.stage_results)
        self.assertEqual(first.parent_state_id, state.state_id)
        self.assertEqual(first.stage_results[-1].input_state_id, state.state_id)
        self.assertEqual(first.stage_results[-1].output_state_id, first.state_id)

    def test_stage_seed_is_stable_and_stage_specific(self):
        state = self.state()
        self.assertEqual(stage_seed(state, "melody"), stage_seed(state, "melody"))
        self.assertNotEqual(stage_seed(state, "melody"), stage_seed(state, "harmony"))

    def test_reroll_index_changes_seed_and_output_without_changing_brief(self):
        state = self.state()
        transform = lambda current, seed: {"seed": seed}
        first = execute_stage(state, "melody", transform, scope="verse.melody", reroll_index=0)
        second = execute_stage(state, "melody", transform, scope="verse.melody", reroll_index=1)
        self.assertNotEqual(first.stage_results[-1].seed, second.stage_results[-1].seed)
        self.assertNotEqual(first.state_id, second.state_id)
        self.assertEqual(first.brief, second.brief)

    def test_negative_reroll_index_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "non-negative"):
            execute_stage(
                self.state(), "melody", lambda *_: {}, scope="verse", reroll_index=-1
            )

    def test_locked_scope_blocks_stage_without_mutating_input(self):
        state = lock_scope(self.state(), "verse.melody")
        with self.assertRaisesRegex(ValueError, "locked"):
            execute_stage(state, "melody", lambda *_: {"notes": []}, scope="verse.melody")
        self.assertIn("verse.melody", state.locked_scopes)
        self.assertEqual(len(state.stage_results), 0)

    def test_lock_and_unlock_create_new_states(self):
        original = self.state()
        locked = lock_scope(original, "chorus")
        unlocked = unlock_scope(locked, "chorus")
        self.assertNotEqual(original.state_id, locked.state_id)
        self.assertNotEqual(locked.state_id, unlocked.state_id)
        self.assertEqual(unlocked.locked_scopes, frozenset())
        self.assertEqual(original.locked_scopes, frozenset())

    def test_failed_or_non_json_stage_does_not_create_child_state(self):
        state = self.state()
        with self.assertRaises(TypeError):
            execute_stage(state, "bad", lambda *_: {"bad": object()}, scope="verse")
        self.assertEqual(state.state_id, "root-state")
        self.assertEqual(state.stage_results, ())

    def test_explain_report_contains_seed_payload_and_lineage(self):
        state = execute_stage(self.state(), "structure", lambda *_: {"bars": 16}, scope="song")
        report = explain_state(state)
        self.assertEqual(report["parent_state_id"], "root-state")
        self.assertEqual(report["stages"][0]["payload"], {"bars": 16})
        self.assertEqual(report["stages"][0]["seed"], stage_seed(self.state(), "structure"))


if __name__ == "__main__":
    unittest.main()
