import json
import tempfile
import unittest
from pathlib import Path

from maqam_stream.rhythm_registry import load_rhythm_records


RECORD = {
    "schema_version": "1.0",
    "rhythm_id": "test-cycle",
    "name": "Test cycle",
    "name_ar": "إيقاع تجريبي",
    "meter": {"numerator": 4, "denominator": 4},
    "subdivisions_per_beat": 2,
    "strokes": [{"position": 0, "sound": "dum", "accent": "strong"}],
    "variant_labels": [],
    "tempo_range_bpm": None,
    "provenance": [
        {"source_id": "test-source", "title": "Test source",
         "locator": "test:record", "license": "test"}
    ],
    "confidence": 0.0,
    "review_status": "unreviewed",
}


class RhythmRegistryTests(unittest.TestCase):
    def test_unreviewed_record_is_loaded_but_not_usable(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rhythms.json"
            path.write_text(json.dumps(RECORD), encoding="utf-8")
            result = load_rhythm_records(path)
        self.assertEqual(len(result.records), 1)
        self.assertEqual(result.usable_records, ())
        self.assertTrue(any("not production-eligible" in x for x in result.warnings))

    def test_approved_record_is_usable(self):
        record = {**RECORD, "review_status": "approved"}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rhythms.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            result = load_rhythm_records(path)
        self.assertEqual(len(result.usable_records), 1)

    def test_invalid_record_is_skipped(self):
        record = {**RECORD, "strokes": [{"position": 99, "sound": "dum", "accent": "strong"}]}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rhythms.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            result = load_rhythm_records(path)
        self.assertEqual(result.records, ())
        self.assertTrue(any("invalid rhythm record" in x for x in result.warnings))

    def test_duplicate_ids_are_not_loaded_twice(self):
        record = {**RECORD, "review_status": "reviewed"}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rhythms.json"
            path.write_text(json.dumps([record, record]), encoding="utf-8")
            result = load_rhythm_records(path)
        self.assertEqual(len(result.records), 1)
        self.assertTrue(any("duplicate rhythm_id" in x for x in result.warnings))

    def test_missing_path_raises(self):
        with self.assertRaises(FileNotFoundError):
            load_rhythm_records("missing-rhythm-registry-path")


if __name__ == "__main__":
    unittest.main()
