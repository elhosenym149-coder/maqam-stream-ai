import json
import tempfile
import unittest
from pathlib import Path

from maqam_stream.knowledge_import import load_knowledge_directory, load_knowledge_file


class KnowledgeImportTests(unittest.TestCase):
    def test_preserves_source_fields_and_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "genres.json"
            source = {"genres": [{"genre_id": "arab_pop", "tempo": {"min": 90, "max": 120}, "mixes": ["trap"]}]}
            path.write_text(json.dumps(source), encoding="utf-8")
            report = load_knowledge_file(path)
            self.assertEqual(len(report.records), 1)
            record = report.records[0]
            self.assertEqual(record.stable_id, "arab_pop")
            self.assertEqual(record.collection, "genres")
            self.assertEqual(record.payload["mixes"], ["trap"])
            self.assertEqual(record.payload["tempo"]["min"], 90)

    def test_directory_reports_duplicate_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.json").write_text(json.dumps({"items": [{"id": "same"}]}), encoding="utf-8")
            (root / "b.json").write_text(json.dumps({"items": [{"id": "same"}]}), encoding="utf-8")
            report = load_knowledge_directory(root)
            self.assertEqual(len(report.records), 2)
            self.assertTrue(any("Duplicate stable ID" in warning for warning in report.warnings))

    def test_rejects_unsupported_file_type(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "source.txt"
            path.write_text("not knowledge", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_knowledge_file(path)


if __name__ == "__main__":
    unittest.main()
