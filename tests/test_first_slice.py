import tempfile
import unittest
from pathlib import Path

from maqam_stream.brief import parse_brief
from maqam_stream.generator import generate_arrangement
from maqam_stream.knowledge import get_maqam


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

    def test_generation_is_deterministic(self):
        brief = parse_brief(EXAMPLE)
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a.mid", Path(tmp) / "b.mid"
            generate_arrangement(brief, str(a))
            generate_arrangement(brief, str(b))
            self.assertEqual(a.read_bytes(), b.read_bytes())


if __name__ == "__main__":
    unittest.main()
