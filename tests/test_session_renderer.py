import unittest
from unittest.mock import patch

from maqam_stream.engine import start_session
from maqam_stream.knowledge_import import KnowledgeRecord
from maqam_stream.knowledge_index import KnowledgeIndex
from maqam_stream.orchestration import SongBrief, SourceChoice, SourceMap
from maqam_stream.session_renderer import render_session_to_midi, validate_plan_against_session


def approved_pop():
    return KnowledgeRecord(
        "styles/pop.yaml", "styles", 0, "pop",
        {
            "id": "pop",
            "names": {"en": "Pop", "ar": "بوب"},
            "taxonomy": {"level": "style"},
            "review_status": "approved",
            "provenance": [{
                "source_id": "source:pop", "locator": "fixture:pop", "license": "permission"
            }],
            "instruments": [{"role": "percussion", "id": "kit", "importance": "core"}],
        },
    )


def render_plan():
    return {
        "schema_version": "1.0",
        "title": "Render me",
        "tempo_bpm": 100,
        "meter": {"numerator": 4, "denominator": 4},
        "root_midi": 60,
        "maqam": {"maqam_id": "rast"},
        "sections": [{"name": "verse", "bars": 4, "energy": 0.5}],
    }


class SessionRendererTests(unittest.TestCase):
    def setUp(self):
        self.index = KnowledgeIndex([approved_pop()])
        self.brief = SongBrief(
            "Render me", ("pop",), ("drums",), ("verse",), 7, "v1",
            tempo_preference=100, tonic=60,
        )
        self.source_map = SourceMap(defaults={
            "drums": (SourceChoice("pop", review_status="approved"),)
        })
        self.session = start_session(self.brief, self.source_map, self.index)

    @patch("maqam_stream.session_renderer.compile_arrangement_plan")
    def test_render_validates_session_and_records_renderer_stage(self, compile_mock):
        compile_mock.return_value = {
            "status": "generated",
            "tempo_bpm": 100,
            "meter": "4/4",
            "sections": [{"name": "verse", "bars": 4}],
            "tracks": ["melody", "bass", "harmony", "drums"],
            "knowledge_status": "reviewed",
            "warnings": [],
        }
        updated, result = render_session_to_midi(
            self.session, render_plan(), "output.mid"
        )
        compile_mock.assert_called_once()
        self.assertEqual(result["status"], "generated")
        self.assertEqual(updated.state.stage_results[-1].stage, "renderer")
        self.assertEqual(updated.state.stage_results[-1].payload["output"], "output.mid")

    def test_title_section_tempo_and_root_must_match_brief(self):
        value = render_plan()
        value["title"] = "Different"
        with self.assertRaisesRegex(ValueError, "title"):
            validate_plan_against_session(self.session, value)
        value = render_plan()
        value["sections"] = [{"name": "chorus"}]
        with self.assertRaisesRegex(ValueError, "section order"):
            validate_plan_against_session(self.session, value)
        value = render_plan()
        value["tempo_bpm"] = 120
        with self.assertRaisesRegex(ValueError, "exact SongBrief BPM"):
            validate_plan_against_session(self.session, value)
        value = render_plan()
        value["root_midi"] = 62
        with self.assertRaisesRegex(ValueError, "tonic"):
            validate_plan_against_session(self.session, value)

    def test_research_mode_cannot_render_production_midi(self):
        research = start_session(
            self.brief, self.source_map,
            KnowledgeIndex([KnowledgeRecord(
                "styles/pop.yaml", "styles", 0, "pop",
                {
                    "id": "pop",
                    "names": {"en": "Pop", "ar": "بوب"},
                    "taxonomy": {"level": "style"},
                    "review_status": "unreviewed",
                    "provenance": [{
                        "source_id": "source:pop", "locator": "fixture:pop", "license": "permission"
                    }],
                },
            )]),
            require_production=False,
        )
        with self.assertRaisesRegex(ValueError, "research-mode"):
            render_session_to_midi(research, render_plan(), "output.mid")

    @patch("maqam_stream.session_renderer.compile_arrangement_plan")
    def test_locked_song_scope_blocks_before_render(self, compile_mock):
        from maqam_stream.pipeline import lock_scope
        from dataclasses import replace
        locked = replace(self.session, state=lock_scope(self.session.state, "song"))
        with self.assertRaisesRegex(ValueError, "locked"):
            render_session_to_midi(locked, render_plan(), "output.mid")
        compile_mock.assert_not_called()

    def test_master_clock_meter_must_match_renderer_global_meter(self):
        from maqam_stream.orchestration import (
            ClockFieldDecision, MasterClock, SectionMeterDecision,
        )
        clock = MasterClock(
            decisions={"tempo_bpm": ClockFieldDecision("tempo_bpm", 100, "user", (), False)},
            section_meters={"verse": SectionMeterDecision("verse", (3, 4), "user", True, ())},
        )
        session = start_session(
            self.brief, self.source_map, self.index, master_clock=clock
        )
        with self.assertRaisesRegex(ValueError, "section meter decisions"):
            validate_plan_against_session(session, render_plan())


if __name__ == "__main__":
    unittest.main()
