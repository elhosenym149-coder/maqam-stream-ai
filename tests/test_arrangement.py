import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch
from pathlib import Path

from maqam_stream.arrangement import compile_arrangement_plan
from maqam_stream.cli import main
from maqam_stream.midi import build_midi


PROVENANCE = [{"source_id": "test-fixture", "title": "Arrangement fixture",
               "locator": "tests/test_arrangement.py", "license": "test-only"}]
MAQAM = {
    "schema_version": "1.0", "maqam_id": "test_maqam", "name": "Test Maqam",
    "tuning_variants": [{"id": "regional-a", "intervals_cents": [0, 200, 350, 500, 700, 900, 1050]}],
    "ajnas": [{"id": "upper-jins", "degrees": [2, 3, 4]}],
    "sayr": [{"id": "ascending", "degrees": [0, 2, 3, 4, 5, 6, 0]}],
    "ghammaz_degree": 4, "cadences": [{"id": "tonic-close", "degrees": [2, 0]}],
    "ornaments": [], "provenance": PROVENANCE, "confidence": 1.0, "review_status": "approved",
}
CHORD = {"schema_version": "1.0", "chord_id": "open-fifth", "name": "Open fifth",
         "intervals_cents": [0, 700], "provenance": PROVENANCE,
         "confidence": 1.0, "review_status": "approved"}
HARMONY_PROGRESSION = {
    "schema_version": "1.0", "progression_id": "two-bars", "name": "Two-bar harmony",
    "steps": [{"chord_id": "open-fifth", "duration_quarters": 4},
              {"chord_id": "open-fifth", "duration_quarters": 4}],
    "provenance": PROVENANCE, "confidence": 1.0, "review_status": "approved",
}
BASS_PATTERN = {
    "schema_version": "1.0", "pattern_id": "whole-root", "name": "Whole-note root",
    "length_quarters": 4,
    "events": [{"start_quarters": 0, "duration_quarters": 4,
                "interval_cents": 0, "velocity": 86}],
    "provenance": PROVENANCE, "confidence": 1.0, "review_status": "approved",
}
BASS_PROGRESSION = {
    "progression_id": "two-bars-bass", "name": "Bass roots", "review_status": "approved",
    "provenance": PROVENANCE,
    "steps": [{"duration_quarters": 4, "bass_root_midi": 36, "bass_pattern_id": "whole-root"},
              {"duration_quarters": 4, "bass_root_midi": 41, "bass_pattern_id": "whole-root"}],
}
RHYTHM = {
    "schema_version": "1.0", "rhythm_id": "fixture-4-4", "name": "Fixture 4/4",
    "name_ar": "إيقاع اختباري", "meter": {"numerator": 4, "denominator": 4},
    "subdivisions_per_beat": 2,
    "strokes": [
        {"position": 0, "sound": "dum", "accent": "strong", "velocity": 110},
        {"position": 2, "sound": "tak", "accent": "medium"},
        {"position": 4, "sound": "dum", "accent": "medium"},
        {"position": 6, "sound": "tak", "accent": "weak"},
    ],
    "variant_labels": [], "tempo_range_bpm": {"min": 60, "max": 160},
    "provenance": PROVENANCE, "confidence": 1.0, "review_status": "approved",
}
PLAN = {
    "schema_version": "1.0", "title": "Integrated arrangement fixture",
    "tempo_bpm": 100, "meter": {"numerator": 4, "denominator": 4}, "root_midi": 60,
    "maqam": MAQAM, "tuning_variant_id": "regional-a",
    "harmony": {"chords": [CHORD], "progressions": [HARMONY_PROGRESSION]},
    "bass": {"patterns": [BASS_PATTERN], "progressions": [BASS_PROGRESSION]},
    "rhythm": RHYTHM, "drum_map": {"dum": 36, "tak": 38},
    "default_drum_duration_ticks": 60,
    "sections": [{
        "name": "A", "bars": 2, "energy": 0.65,
        "harmony_progression_id": "two-bars", "harmony_root_midi": 48,
        "bass_progression_id": "two-bars-bass",
        "melody": {"sayr_id": "ascending", "cadence_id": "tonic-close", "events": [
            {"start_quarters": 0, "duration_quarters": 1, "sayr_step": 0, "velocity": 90},
            {"start_quarters": 1, "duration_quarters": 1, "sayr_step": 1, "velocity": 86},
            {"start_quarters": 2, "duration_quarters": 1, "sayr_step": 2, "velocity": 88},
            {"start_quarters": 3, "duration_quarters": 1, "sayr_step": 3, "velocity": 90},
            {"start_quarters": 4, "duration_quarters": 1, "sayr_step": 4, "velocity": 92},
            {"start_quarters": 5, "duration_quarters": 1, "sayr_step": 5, "velocity": 94},
            {"start_quarters": 6, "duration_quarters": 1, "sayr_step": 6, "velocity": 88},
            {"start_quarters": 7, "duration_quarters": 1, "sayr_step": 6, "velocity": 86},
        ]},
    }],
}


class ArrangementCompilerTests(unittest.TestCase):
    def test_compiles_four_role_tracks_and_writes_valid_midi(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "integrated.mid"
            result = compile_arrangement_plan(PLAN, target)
            payload = target.read_bytes()
            self.assertEqual(result["tracks"], ["melody", "bass", "harmony", "drums"])
            self.assertEqual(result["total_bars"], 2)
            self.assertTrue(payload.startswith(b"MThd"))
            self.assertEqual(payload[8:10], b"\x00\x01")
            self.assertEqual(int.from_bytes(payload[10:12], "big"), 5)
            self.assertEqual(result["knowledge_status"],
                             "all embedded records passed explicit production review gates")
            self.assertGreater(len(payload), 150)

    def test_auto_melody_uses_selected_sayr_and_cadence(self):
        section = {
            **PLAN["sections"][0],
            "melody": {
                "sayr_id": "ascending",
                "cadence_id": "tonic-close",
                "auto_generate": True,
            },
        }
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "auto-sayr.mid"
            result = compile_arrangement_plan(
                {**PLAN, "sections": [section]}, target
            )
            self.assertEqual(
                result["melody_generation"]["A"], "deterministic_sayr_starter"
            )
            self.assertTrue(target.read_bytes().startswith(b"MThd"))
            self.assertEqual(int.from_bytes(target.read_bytes()[10:12], "big"), 5)

    def test_auto_melody_requires_sayr_and_matching_cadence_endpoint(self):
        section = {
            **PLAN["sections"][0],
            "melody": {"auto_generate": True},
        }
        with self.assertRaisesRegex(ValueError, "requires a reviewed sayr_id"):
            compile_arrangement_plan({**PLAN, "sections": [section]}, "unused.mid")

        section = {
            **PLAN["sections"][0],
            "melody": {
                "sayr_id": "ascending",
                "cadence_id": "tonic-close",
                "auto_generate": True,
            },
        }
        bad_maqam = {
            **MAQAM,
            "cadences": [{"id": "wrong-close", "degrees": [2, 1]}],
        }
        section["melody"]["cadence_id"] = "wrong-close"
        with self.assertRaisesRegex(ValueError, "does not contain the selected cadence endpoint"):
            compile_arrangement_plan(
                {**PLAN, "maqam": bad_maqam, "sections": [section]}, "unused.mid"
            )

    def test_render_plan_cli_writes_midi_and_json_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            input_path = Path(tmp) / "plan.json"
            output_path = Path(tmp) / "cli.mid"
            input_path.write_text(json.dumps(PLAN), encoding="utf-8")
            stdout = StringIO()
            with patch("sys.argv", ["maqam-stream", "render-plan", "--input",
                                    str(input_path), "--output", str(output_path)]):
                with redirect_stdout(stdout):
                    code = main()
            result = json.loads(stdout.getvalue())
            self.assertEqual(code, 0)
            self.assertTrue(output_path.exists())
            self.assertEqual(result["status"], "generated")
            self.assertEqual(result["tracks"], ["melody", "bass", "harmony", "drums"])

    def test_unreviewed_maqam_is_blocked(self):
        bad = {**PLAN, "maqam": {**MAQAM, "review_status": "research_only"}}
        with self.assertRaisesRegex(ValueError, "maqam is not production-approved"):
            compile_arrangement_plan(bad, "unused.mid")

    def test_rhythm_meter_must_match_arrangement(self):
        bad = {**PLAN, "rhythm": {**RHYTHM, "meter": {"numerator": 6, "denominator": 8}}}
        with self.assertRaisesRegex(ValueError, "rhythm meter does not match"):
            compile_arrangement_plan(bad, "unused.mid")

    def test_harmony_progression_must_fill_section_exactly(self):
        bad_prog = {**HARMONY_PROGRESSION, "steps": [
            {"chord_id": "open-fifth", "duration_quarters": 2}]}
        bad = {**PLAN, "harmony": {"chords": [CHORD], "progressions": [bad_prog]}}
        with self.assertRaisesRegex(ValueError, "does not fill section"):
            compile_arrangement_plan(bad, "unused.mid")

    def test_sayr_degree_sequence_and_cadence_endpoint_are_checked(self):
        section = {**PLAN["sections"][0], "melody": {
            **PLAN["sections"][0]["melody"],
            "events": [{**PLAN["sections"][0]["melody"]["events"][-1], "sayr_step": 1}],
        }}
        bad = {**PLAN, "sections": [section]}
        with self.assertRaisesRegex(ValueError, "final melody degree"):
            compile_arrangement_plan(bad, "unused.mid")

    def test_unknown_drum_sound_mapping_is_rejected(self):
        bad = {**PLAN, "drum_map": {"dum": 36}}
        with self.assertRaisesRegex(ValueError, "drum_map is missing"):
            compile_arrangement_plan(bad, "unused.mid")

    def test_microtonal_harmony_uses_mpe_channel_per_note_rendering(self):
        micro_chord = {**CHORD, "intervals_cents": [0, 350]}
        plan = {**PLAN, "harmony": {"chords": [micro_chord],
                                   "progressions": [HARMONY_PROGRESSION]}}
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "microtonal-harmony.mid"
            result = compile_arrangement_plan(plan, target)
            payload = target.read_bytes()
            self.assertTrue(payload.startswith(b"MThd"))
            self.assertEqual(int.from_bytes(payload[10:12], "big"), 5)
            self.assertTrue(any("MPE" in warning for warning in result["warnings"]))
            self.assertTrue(any(bytes((0xE0 | channel,)) in payload for channel in range(1, 9)))


    def test_microtonal_bass_uses_isolated_mpe_upper_zone(self):
        micro_pattern = {**BASS_PATTERN, "events": [
            {**BASS_PATTERN["events"][0], "interval_cents": 50}
        ]}
        plan = {**PLAN, "bass": {
            "patterns": [micro_pattern],
            "progressions": [BASS_PROGRESSION],
        }}
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "microtonal-bass.mid"
            result = compile_arrangement_plan(plan, target)
            payload = target.read_bytes()
            self.assertTrue(payload.startswith(b"MThd"))
            self.assertEqual(int.from_bytes(payload[10:12], "big"), 5)
            # Upper-zone bass member channel 15 (zero-based 14) carries pitch bend.
            self.assertIn(bytes((0xE0 | 14,)), payload)
            self.assertTrue(any("upper zone" in warning for warning in result["warnings"]))

    def test_jins_segment_and_ghammaz_landmark_are_enforced(self):
        section = {**PLAN["sections"][0], "melody": {
            **PLAN["sections"][0]["melody"],
            "jins_segments": [{"jins_id": "upper-jins", "start_event": 1, "end_event": 4}],
            "ghammaz_event_index": 3,
        }}
        with tempfile.TemporaryDirectory() as tmp:
            result = compile_arrangement_plan({**PLAN, "sections": [section]},
                                              Path(tmp) / "jins-valid.mid")
            self.assertEqual(result["tuning_variant_id"], "regional-a")
        bad_section = {**section, "melody": {
            **section["melody"],
            "jins_segments": [{"jins_id": "upper-jins", "start_event": 0, "end_event": 4}],
        }}
        with self.assertRaisesRegex(ValueError, "leaves selected jins"):
            compile_arrangement_plan({**PLAN, "sections": [bad_section]}, "unused.mid")

    def test_ghammaz_landmark_must_match_reviewed_degree(self):
        section = {**PLAN["sections"][0], "melody": {
            **PLAN["sections"][0]["melody"], "ghammaz_event_index": 0,
        }}
        with self.assertRaisesRegex(ValueError, "does not use the maqam ghammaz degree"):
            compile_arrangement_plan({**PLAN, "sections": [section]}, "unused.mid")

    def test_rhythm_stroke_cannot_overrun_bar(self):
        rhythm = {**RHYTHM, "strokes": [
            *RHYTHM["strokes"],
            {"position": 7, "sound": "dum", "accent": "strong", "duration_ticks": 500},
        ]}
        with self.assertRaisesRegex(ValueError, "crosses the bar boundary"):
            compile_arrangement_plan({**PLAN, "rhythm": rhythm}, "unused.mid")

    def test_fractional_quarter_section_is_not_silently_rounded(self):
        bad = {**PLAN, "meter": {"numerator": 5, "denominator": 8},
               "rhythm": {**RHYTHM, "meter": {"numerator": 5, "denominator": 8}},
               "sections": [{**PLAN["sections"][0], "bars": 1}]}
        with self.assertRaisesRegex(ValueError, "whole quarter notes"):
            compile_arrangement_plan(bad, "unused.mid")


if __name__ == "__main__":
    unittest.main()
