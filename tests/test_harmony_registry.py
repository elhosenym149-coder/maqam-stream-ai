import json
import tempfile
import unittest
from pathlib import Path

from maqam_stream.harmony_registry import load_harmony_records

PROVENANCE = [{"source_id": "fixture", "title": "Test fixture",
               "locator": "test:harmony", "license": "test"}]
CHORD = {"schema_version": "1.0", "chord_id": "triad", "name": "Explicit triad",
         "intervals_cents": [0, 400, 700], "provenance": PROVENANCE,
         "confidence": 1.0, "review_status": "unreviewed"}
PROGRESSION = {"schema_version": "1.0", "progression_id": "loop", "name": "Loop",
               "steps": [{"chord_id": "triad", "duration_quarters": 4}],
               "provenance": PROVENANCE, "confidence": 0.9, "review_status": "approved"}


class HarmonyRegistryTests(unittest.TestCase):
    def test_keeps_unreviewed_records_but_blocks_them_from_production(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "harmony.json"
            path.write_text(json.dumps([CHORD, PROGRESSION]), encoding="utf-8")
            result = load_harmony_records(path)
        self.assertEqual(len(result.chords), 1)
        self.assertEqual(len(result.progressions), 1)
        self.assertEqual(result.usable_chords, ())
        self.assertEqual(len(result.usable_progressions), 1)

    def test_duplicate_ids_are_not_loaded_twice(self):
        approved = {**CHORD, "review_status": "approved"}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "harmony.json"
            path.write_text(json.dumps([approved, approved]), encoding="utf-8")
            result = load_harmony_records(path)
        self.assertEqual(len(result.chords), 1)
        self.assertTrue(any("duplicate chord_id" in item for item in result.warnings))

    def test_invalid_record_is_reported(self):
        bad = {**CHORD, "intervals_cents": [0, 0, 700]}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "harmony.json"
            path.write_text(json.dumps(bad), encoding="utf-8")
            result = load_harmony_records(path)
        self.assertEqual(result.chords, ())
        self.assertTrue(any("invalid harmony record" in item for item in result.warnings))

    def test_missing_path_raises(self):
        with self.assertRaises(FileNotFoundError):
            load_harmony_records("missing-harmony-knowledge")


if __name__ == "__main__":
    unittest.main()
