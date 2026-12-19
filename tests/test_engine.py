import unittest

from maqam_stream.blend import BlendCompatibilityRule, BlendRuleBook
from maqam_stream.engine import (
    apply_source_map_remix,
    redo_session,
    run_engine_stage,
    start_session,
    undo_session,
)
from maqam_stream.knowledge_import import KnowledgeRecord
from maqam_stream.knowledge_index import KnowledgeIndex
from maqam_stream.orchestration import SongBrief, SourceChoice, SourceMap
from maqam_stream.remix import shift_source_weight, transfer_role_style


def genre_record(style_id, status="approved"):
    return KnowledgeRecord(
        f"styles/{style_id}.yaml", "styles", 0, style_id,
        {
            "id": style_id,
            "names": {"en": style_id, "ar": style_id},
            "taxonomy": {"level": "style"},
            "review_status": status,
            "provenance": [{
                "source_id": f"source:{style_id}",
                "locator": f"fixture:{style_id}",
                "license": "permission",
            }],
        },
    )





def scale_record(status="unreviewed"):
    payload = {
        "name": {"en": "Pelog (approximate)", "ar": "بيلوج (تقريبي)"},
        "cents": [0, 120, 270, 540, 670, 800, 950, 1200],
        "microtonal": True,
        "verify": status != "approved",
        "review_status": status,
        "provenance": [{
            "source_id": "scale:pelog:fixture",
            "locator": "fixture:scale",
            "license": "permission",
        }],
    }
    if status != "approved":
        payload["todo"] = "Gamelan intonation differs by ensemble."
    return KnowledgeRecord(
        "maqam-daw/maqamat.yaml", "maqamat", 0, "pelog_approx", payload
    )


class IntegratedEngineTests(unittest.TestCase):
    def setUp(self):
        self.brief = SongBrief(
            "Integrated", ("pop",), ("drums",), ("verse", "chorus"), 17, "fixture-v1"
        )
        self.source_map = SourceMap(defaults={
            "drums": (SourceChoice("pop", influence_strength=0.8),)
        })
        self.index = KnowledgeIndex([genre_record("pop"), genre_record("trap")])

    def test_start_session_binds_approved_sources_and_creates_history(self):
        session = start_session(self.brief, self.source_map, self.index)
        self.assertEqual(len(session.source_bindings), 2)
        self.assertEqual(len(session.role_profiles), 2)
        self.assertTrue(all(item.profile.role == "drums" for item in session.role_profiles))
        self.assertTrue(all(item.production_eligible for item in session.source_bindings))
        self.assertEqual(session.history.root_state_id, session.state.state_id)

    def test_unreviewed_source_is_research_only_and_not_production(self):
        index = KnowledgeIndex([genre_record("pop", status="unreviewed")])
        with self.assertRaisesRegex(ValueError, "cannot bind genre"):
            start_session(self.brief, self.source_map, index)
        session = start_session(
            self.brief, self.source_map, index, require_production=False
        )
        self.assertFalse(session.source_bindings[0].production_eligible)
        self.assertTrue(any(item.code == "SOURCE_RESEARCH_ONLY" for item in session.diagnostics))

    def test_stage_execution_and_undo_redo_are_connected(self):
        session = start_session(self.brief, self.source_map, self.index)
        session = run_engine_stage(
            session, "melody", lambda *_: {"notes": [60, 62, 64]}, scope="verse.drums"
        )
        generated = session.state
        self.assertEqual(generated.stage_results[-1].scope, "verse.drums")
        session = undo_session(session, self.index)
        self.assertNotEqual(session.state.state_id, generated.state_id)
        session = redo_session(session, self.index)
        self.assertEqual(session.state.state_id, generated.state_id)

    def test_remix_revalidates_knowledge_and_invalidates_stale_stage_outputs(self):
        session = start_session(self.brief, self.source_map, self.index)
        session = run_engine_stage(session, "rhythm", lambda *_: {"steps": [1, 0]}, scope="verse.drums")
        self.assertEqual(len(session.state.stage_results), 1)
        session = apply_source_map_remix(
            session,
            self.index,
            lambda source_map, brief: shift_source_weight(
                source_map, brief, "verse", "drums", "pop", 2.0
            ),
            operation="shift_weights",
            explanation="Raised pop drum influence",
            scope="verse.drums",
        )
        self.assertEqual(session.state.stage_results, ())
        self.assertEqual(session.state.parent_state_id, session.history.nodes[session.state.state_id].parent_id)

    def test_remix_cannot_bypass_production_gate(self):
        session = start_session(self.brief, self.source_map, self.index)
        index = KnowledgeIndex([
            genre_record("pop"), genre_record("trap"),
            genre_record("research", status="unreviewed"),
        ])
        with self.assertRaisesRegex(ValueError, "cannot bind genre"):
            apply_source_map_remix(
                session,
                index,
                lambda source_map, brief: transfer_role_style(
                    source_map, brief, "verse", "drums", "research"
                ),
                operation="transfer_style",
                explanation="Transfer trap style",
                scope="verse.drums",
            )

    def test_remix_respects_locked_scope(self):
        from dataclasses import replace
        from maqam_stream.pipeline import lock_scope
        session = start_session(self.brief, self.source_map, self.index)
        locked_state = lock_scope(session.state, "verse.drums")
        session = replace(session, state=locked_state)
        with self.assertRaisesRegex(ValueError, "locked"):
            apply_source_map_remix(
                session, self.index,
                lambda source_map, brief: source_map,
                operation="noop", explanation="No-op", scope="verse.drums",
            )

    def test_requested_maqam_is_bound_through_scale_review_gate(self):
        index = KnowledgeIndex([genre_record("pop"), scale_record("unreviewed")])
        brief = SongBrief(
            "Tonal", ("pop",), ("drums",), ("verse",), 5, "fixture-v1",
            maqam="pelog_approx",
        )
        with self.assertRaisesRegex(ValueError, "cannot bind requested maqam/scale"):
            start_session(brief, self.source_map, index)
        session = start_session(
            brief, self.source_map, index, require_production=False
        )
        self.assertEqual(session.scale_definition.scale_id, "pelog_approx")
        self.assertFalse(session.scale_definition.production_eligible)
        self.assertTrue(session.scale_definition.verify_source)

    def test_approved_maqam_can_be_bound_for_production(self):
        index = KnowledgeIndex([genre_record("pop"), scale_record("approved")])
        brief = SongBrief(
            "Tonal", ("pop",), ("drums",), ("verse",), 5, "fixture-v1",
            maqam="pelog_approx",
        )
        session = start_session(brief, self.source_map, index)
        self.assertTrue(session.scale_definition.production_eligible)

    def test_rulebook_is_retained_across_session_history(self):
        brief = SongBrief("Blend", ("pop", "trap"), ("drums",), ("verse",), 1, "v1")
        source_map = SourceMap(defaults={"drums": (
            SourceChoice("pop"), SourceChoice("trap"),
        )})
        rulebook = BlendRuleBook((BlendCompatibilityRule(
            "pop", "trap", 0.8, True, "approved", "review:pop-trap"
        ),))
        session = start_session(
            brief, source_map, self.index, blend_rulebook=rulebook
        )
        session = run_engine_stage(session, "structure", lambda *_: {"bars": 16}, scope="song")
        session = undo_session(session, self.index)
        self.assertIs(session.blend_rulebook, rulebook)


if __name__ == "__main__":
    unittest.main()
