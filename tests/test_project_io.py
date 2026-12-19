import copy
import unittest
import tempfile
from pathlib import Path

from maqam_stream.engine import run_engine_stage, start_session, undo_session
from maqam_stream.knowledge_import import KnowledgeRecord
from maqam_stream.knowledge_index import KnowledgeIndex
from maqam_stream.orchestration import (
    ClockFieldDecision,
    Diagnostic,
    MasterClock,
    SectionMeterDecision,
    SongBrief,
    SourceChoice,
    SourceMap,
)
from maqam_stream.project_io import (
    project_from_dict,
    project_from_json,
    project_to_dict,
    project_to_json,
    save_project,
    load_project,
)


def approved_style():
    return KnowledgeRecord(
        "styles/pop.yaml", "styles", 0, "pop",
        {
            "id": "pop",
            "names": {"en": "Pop", "ar": "بوب"},
            "taxonomy": {"level": "style"},
            "review_status": "approved",
            "provenance": [{
                "source_id": "source:pop",
                "locator": "fixture:pop",
                "license": "permission",
            }],
            "instruments": [{"role": "percussion", "id": "kit", "importance": "core"}],
            "rhythms": ["pop.beat"],
        },
    )


class ProjectIOTests(unittest.TestCase):
    def setUp(self):
        self.index = KnowledgeIndex([approved_style()])
        self.brief = SongBrief(
            "Portable project",
            ("pop",),
            ("drums",),
            ("verse",),
            33,
            "knowledge-v2",
            style_weights={"pop": 1.0},
            mood=("warm",),
            tempo_preference=100,
            tonic="D",
            references=("ref:source",),
        )
        self.source_map = SourceMap(defaults={
            "drums": (SourceChoice("pop", review_status="approved"),)
        })
        self.clock = MasterClock(
            decisions={
                "tempo_bpm": ClockFieldDecision("tempo_bpm", 100.0, "user_lock", ("user_lock",), False),
                "meter": ClockFieldDecision("meter", (4, 4), "drums", ("drums",), False),
                "tonic": ClockFieldDecision("tonic", "D", "user_lock", ("user_lock",), False),
            },
            diagnostics=(Diagnostic("CLOCK_TEST", "Clock preserved.", "info"),),
            section_meters={
                "verse": SectionMeterDecision("verse", (4, 4), "drums", False, ("drums",))
            },
        )

    def make_branched_session(self):
        session = start_session(
            self.brief, self.source_map, self.index, master_clock=self.clock
        )
        first = run_engine_stage(
            session, "rhythm", lambda *_: {"steps": [1, 0, 1, 0]},
            scope="verse.drums",
        )
        session = undo_session(first, self.index)
        second = run_engine_stage(
            session, "rhythm", lambda *_: {"steps": [1, 1, 0, 1]},
            scope="verse.drums", reroll_index=1,
        )
        return second

    def test_project_json_round_trip_preserves_active_state_and_history_branches(self):
        session = self.make_branched_session()
        serialized = project_to_json(session)
        restored = project_from_json(serialized, self.index)
        self.assertEqual(restored.state.state_id, session.state.state_id)
        self.assertEqual(restored.state.stage_results, session.state.stage_results)
        self.assertEqual(restored.state.stage_results[-1].scope, "verse.drums")
        self.assertEqual(
            set(restored.history.nodes[restored.history.root_state_id].children),
            set(session.history.nodes[session.history.root_state_id].children),
        )
        self.assertEqual(restored.state.brief.mood, ("warm",))
        self.assertEqual(restored.state.master_clock.meter_for("verse"), (4, 4))
        self.assertEqual(restored.blend_rulebook, session.blend_rulebook)

    def test_project_dict_round_trip_preserves_clock_diagnostics_and_role_bindings(self):
        session = start_session(
            self.brief, self.source_map, self.index, master_clock=self.clock
        )
        restored = project_from_dict(project_to_dict(session), self.index)
        self.assertEqual(restored.state.master_clock.value("tempo_bpm"), 100.0)
        self.assertEqual(restored.state.master_clock.diagnostics[0].code, "CLOCK_TEST")
        self.assertEqual(restored.role_profiles[0].profile.role, "drums")

    def test_save_and_load_project_file_round_trip(self):
        session = self.make_branched_session()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "song.project.json"
            saved = save_project(session, path)
            self.assertTrue(saved.exists())
            restored = load_project(path, self.index)
            self.assertEqual(restored.state.state_id, session.state.state_id)

    def test_unknown_project_schema_is_rejected(self):
        data = project_to_dict(self.make_branched_session())
        data["project_schema_version"] = "99"
        with self.assertRaisesRegex(ValueError, "unsupported project schema"):
            project_from_dict(data, self.index)

    def test_broken_history_parent_child_link_is_rejected(self):
        data = project_to_dict(self.make_branched_session())
        corrupted = copy.deepcopy(data)
        corrupted["history"]["nodes"][0]["children"] = []
        with self.assertRaisesRegex(ValueError, "broken parent-child"):
            project_from_dict(corrupted, self.index)

    def test_restore_rechecks_every_saved_branch_against_production_gates(self):
        research_index = KnowledgeIndex([KnowledgeRecord(
            "styles/pop.yaml", "styles", 0, "pop",
            {
                "id": "pop",
                "names": {"en": "Pop", "ar": "بوب"},
                "taxonomy": {"level": "style"},
                "review_status": "unreviewed",
                "provenance": [{
                    "source_id": "source:pop",
                    "locator": "fixture:pop",
                    "license": "permission",
                }],
            },
        )])
        research = start_session(
            self.brief, self.source_map, research_index, require_production=False
        )
        data = project_to_dict(research)
        data["require_production"] = True
        with self.assertRaisesRegex(ValueError, "cannot bind genre"):
            project_from_dict(data, research_index)

    def test_invalid_json_is_reported_as_project_error(self):
        with self.assertRaisesRegex(ValueError, "invalid project JSON"):
            project_from_json("{bad json", self.index)


if __name__ == "__main__":
    unittest.main()
