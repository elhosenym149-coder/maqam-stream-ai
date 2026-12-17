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

    def test_yaml_multi_document_stream_is_loaded(self):
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML optional dependency is not installed")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "genres.yaml"
            path.write_text(
                "id: genre.one\nname: One\n---\nid: genre.two\nname: Two\n",
                encoding="utf-8",
            )
            report = load_knowledge_file(path)
            self.assertEqual([r.stable_id for r in report.records], ["genre.one", "genre.two"])
            self.assertEqual([r.index for r in report.records], [0, 1])

    def test_keyed_rhythm_map_uses_keys_as_ids_without_mutating_payload(self):
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML optional dependency is not installed")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rhythms.arabic.yaml"
            path.write_text(
                "maqsum:\n  steps_per_bar: 8\n  skeleton: D---T-D-\n"
                "baladi:\n  steps_per_bar: 8\n  skeleton: D-T-D-T-\n",
                encoding="utf-8",
            )
            report = load_knowledge_file(path)
            self.assertEqual([r.stable_id for r in report.records], ["maqsum", "baladi"])
            self.assertEqual(report.records[0].payload, {"steps_per_bar": 8, "skeleton": "D---T-D-"})

    def test_keyed_maqam_map_uses_keys_as_ids(self):
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML optional dependency is not installed")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "maqamat.yaml"
            path.write_text("rast:\n  intervals: [0, 200, 400]\n", encoding="utf-8")
            report = load_knowledge_file(path)
            self.assertEqual(report.records[0].stable_id, "rast")
            self.assertEqual(report.records[0].collection, "maqamat")


if __name__ == "__main__":
    unittest.main()
