import json
import tempfile
import unittest
from pathlib import Path

from maqam_stream.maqam_registry import load_maqam_records


RECORD = {
    "schema_version": "1.0",
    "maqam_id": "test-maqam",
    "name": "Test Maqam",
    "tuning_variants": [
        {"id": "variant-a", "intervals_cents": [0, 200, 350, 500, 700, 900, 1050]}
    ],
    "ajnas": [{"id": "lower", "degrees": [0, 1, 2, 3]}],
    "sayr": [{"id": "path", "degrees": [0, 1, 2, 3, 2, 1, 0]}],
    "ghammaz_degree": 4,
    "cadences": [{"id": "close", "degrees": [2, 1, 0]}],
    "ornaments": [],
    "provenance": [
        {"source_id": "test-source", "title": "Test source",
         "locator": "test:record", "license": "test"}
    ],
    "confidence": 0.9,
    "review_status": "unreviewed",
}


class MaqamRegistryTests(unittest.TestCase):
    def test_unreviewed_record_is_loaded_but_not_production_eligible(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "maqamat.json"
            path.write_text(json.dumps(RECORD), encoding="utf-8")
            result = load_maqam_records(path)
        self.assertEqual(len(result.records), 1)
        self.assertEqual(result.usable_records, ())
        self.assertTrue(any("not production-eligible" in item for item in result.warnings))

    def test_reviewed_record_is_production_eligible(self):
        record = {**RECORD, "review_status": "reviewed"}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "maqamat.json"
            path.write_text(json.dumps([record]), encoding="utf-8")
            result = load_maqam_records(path)
        self.assertEqual(len(result.usable_records), 1)
        self.assertEqual(result.usable_records[0]["maqam_id"], "test-maqam")

    def test_invalid_record_is_reported_and_skipped(self):
        record = {**RECORD, "ghammaz_degree": 99}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "maqamat.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            result = load_maqam_records(path)
        self.assertEqual(result.records, ())
        self.assertTrue(any("invalid maqam record" in item for item in result.warnings))

    def test_duplicate_ids_are_not_loaded_twice(self):
        record = {**RECORD, "review_status": "approved"}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "maqamat.json"
            path.write_text(json.dumps([record, record]), encoding="utf-8")
            result = load_maqam_records(path)
        self.assertEqual(len(result.records), 1)
        self.assertTrue(any("duplicate maqam_id" in item for item in result.warnings))

    def test_missing_path_raises(self):
        with self.assertRaises(FileNotFoundError):
            load_maqam_records("does-not-exist-maqam-registry")


if __name__ == "__main__":
    unittest.main()
