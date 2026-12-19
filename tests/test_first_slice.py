import tempfile
from dataclasses import replace
import unittest
from pathlib import Path

from maqam_stream.brief import parse_brief
from maqam_stream.generator import generate_arrangement
from maqam_stream.knowledge import get_maqam
from maqam_stream.knowledge_import import KnowledgeRecord
from maqam_stream.knowledge_index import KnowledgeIndex


EXAMPLE = {
    "schema_version": "0.1",
    "title": "test",
    "tempo_bpm": 105,
    "meter": {"numerator": 4, "denominator": 4},
    "tonal_center": {"midi_note": 60},
    "maqam": "rast",
    "sections": [{"name": "verse", "bars": 2, "energy": 0.6}],
    "roles": ["melody", "bass", "harmony", "drums"],
    "seed": 17,
}


class BriefTests(unittest.TestCase):
    def test_valid_brief(self):
        brief = parse_brief(EXAMPLE)
        self.assertEqual(brief.tempo_bpm, 105)
        self.assertEqual(brief.maqam, "rast")

    def test_invalid_tempo_rejected(self):
        bad = dict(EXAMPLE, tempo_bpm=999)
        with self.assertRaises(ValueError):
            parse_brief(bad)

    def test_unknown_role_rejected(self):
        bad = dict(EXAMPLE, roles=["banjo"])
        with self.assertRaises(ValueError):
            parse_brief(bad)

    def test_unknown_maqam_rejected(self):
        with self.assertRaises(ValueError):
            get_maqam("unknown-maqam")

    def test_non_object_brief_rejected(self):
        with self.assertRaises(ValueError):
            parse_brief([])

    def test_malformed_section_rejected(self):
        bad = dict(EXAMPLE, sections=["verse"])
        with self.assertRaises(ValueError):
            parse_brief(bad)

    def test_non_array_roles_rejected(self):
        bad = dict(EXAMPLE, roles="melody")
        with self.assertRaises(ValueError):
            parse_brief(bad)


class MidiGenerationTests(unittest.TestCase):
    def test_generates_type_one_midi_with_expected_tracks(self):
        brief = parse_brief(EXAMPLE)
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "test.mid"
            result = generate_arrangement(brief, str(target))
            data = target.read_bytes()
            self.assertTrue(data.startswith(b"MThd"))
            self.assertEqual(data[8:10], b"\x00\x01")
            self.assertEqual(int.from_bytes(data[10:12], "big"), 5)
            self.assertEqual(result["tracks"], ["melody", "bass", "harmony", "drums"])
            self.assertGreater(len(data), 100)
            self.assertIn(b"\xb0\x65\x00", data)
            self.assertIn(b"\xb0\x06\x02", data)
            self.assertIn(b"\xe0", data)

    def test_generator_blocks_unreviewed_source_maqam_and_reports_seed_fallback(self):
        brief = parse_brief(EXAMPLE)
        source = KnowledgeRecord(
            "maqamat.yaml", "maqamat", 0, "rast",
            {"name": {"en": "Rast"}, "cents": [0, 200, 350, 500, 700, 900, 1050, 1200],
             "ajnas": [], "alt_upper": [], "tonic_default": "C", "microtonal": True},
        )
        index = KnowledgeIndex([source])
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "source-gated.mid"
            result = generate_arrangement(brief, str(target), knowledge_index=index)
            self.assertTrue(target.exists())
            self.assertEqual(result["maqam_source"], "starter_seed")
            self.assertTrue(any("research-only" in warning for warning in result["warnings"]))
            self.assertTrue(any("starter approximations" in warning for warning in result["warnings"]))

    def test_generator_uses_reviewed_source_maqam_when_gate_passes(self):
        brief = parse_brief(EXAMPLE)
        source = KnowledgeRecord(
            "maqamat.yaml", "maqamat", 0, "rast",
            {"name": {"en": "Rast Source"}, "cents": [0, 200, 350, 500, 700, 900, 1050, 1200],
             "ajnas": [], "alt_upper": [], "tonic_default": "C", "microtonal": True,
             "review_status": "approved",
             "provenance": [{"source_id": "book", "locator": "page:12", "license": "permission"}]},
        )
        index = KnowledgeIndex([source])
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "reviewed-source.mid"
            result = generate_arrangement(brief, str(target), knowledge_index=index)
            self.assertTrue(target.exists())
            self.assertEqual(result["maqam_source"], "reviewed_source")
            self.assertEqual(result["maqam"], "Rast Source")
            self.assertIsNotNone(result["maqam_knowledge_id"])
            self.assertFalse(any("starter approximations" in warning for warning in result["warnings"]))
            self.assertTrue(any("passed review/provenance" in warning for warning in result["warnings"]))

    def test_generator_blocks_unreviewed_genre_profile(self):
        brief = replace(parse_brief(EXAMPLE), style=("arabic.classical_forms.muwashshah",))
        source = KnowledgeRecord(
            "styles/muwashshah.yaml", "styles", 0, "arabic.classical_forms.muwashshah",
            {"names": {"ar": "موشح", "en": "Muwashshah"}, "taxonomy": {"level": "subgenre"},
             "tempo": {"bpm": {"min": 50, "max": 140, "typical": 90}}, "meter": ["10/8"]},
        )
        index = KnowledgeIndex([source])
        with tempfile.TemporaryDirectory() as tmp:
            result = generate_arrangement(brief, str(Path(tmp) / "blocked-style.mid"), knowledge_index=index)
        self.assertEqual(result["style_profiles_used"], [])
        self.assertTrue(any("research-only" in warning for warning in result["warnings"]))

    def test_generator_uses_approved_genre_profile_as_constraints_only(self):
        brief = replace(parse_brief(EXAMPLE), tempo_bpm=130, style=("pop",))
        source = KnowledgeRecord(
            "styles/pop.yaml", "styles", 0, "pop",
            {"names": {"en": "Pop"}, "taxonomy": {"level": "genre"},
             "tempo": {"bpm": {"min": 60, "max": 100, "typical": 90}},
             "meter": ["4/4"], "review_status": "approved",
             "provenance": [{"source_id": "book", "locator": "page:12", "license": "permission"}]},
        )
        index = KnowledgeIndex([source])
        with tempfile.TemporaryDirectory() as tmp:
            result = generate_arrangement(brief, str(Path(tmp) / "approved-style.mid"), knowledge_index=index)
        self.assertEqual(result["style_profiles_used"][0]["style_id"], "pop")
        self.assertTrue(any("above style 'pop' maximum 100 BPM" in warning for warning in result["warnings"]))

    def test_generation_is_deterministic(self):
        brief = parse_brief(EXAMPLE)
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a.mid", Path(tmp) / "b.mid"
            generate_arrangement(brief, str(a))
            generate_arrangement(brief, str(b))
            self.assertEqual(a.read_bytes(), b.read_bytes())

from maqam_stream.rhythm import build_bar_hits


class RhythmEngineTests(unittest.TestCase):
    def test_4_4_pattern_uses_quarter_note_pulse(self):
        hits = build_bar_hits(0, 4, 4, 0.5)
        self.assertIn((0, 36), [(hit.tick, hit.note) for hit in hits])
        self.assertIn((960, 38), [(hit.tick, hit.note) for hit in hits])
        self.assertEqual(sum(hit.note == 42 for hit in hits), 4)

    def test_5_8_pattern_uses_eighth_note_pulse(self):
        hits = build_bar_hits(100, 5, 8, 0.4)
        hat_ticks = [hit.tick for hit in hits if hit.note == 42]
        self.assertEqual(hat_ticks, [100, 340, 580, 820, 1060])
        self.assertIn((580, 38), [(hit.tick, hit.note) for hit in hits])

    def test_high_energy_adds_offbeat_hats(self):
        low = build_bar_hits(0, 4, 4, 0.3)
        high = build_bar_hits(0, 4, 4, 0.9)
        self.assertEqual(sum(hit.note == 42 for hit in low), 4)
        self.assertEqual(sum(hit.note == 42 for hit in high), 8)

    def test_invalid_energy_rejected(self):
        with self.assertRaises(ValueError):
            build_bar_hits(0, 4, 4, 1.5)


if __name__ == "__main__":
    unittest.main()
