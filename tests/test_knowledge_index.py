import unittest
from maqam_stream.knowledge_import import KnowledgeRecord
from maqam_stream.knowledge_index import KnowledgeIndex


class KnowledgeIndexTests(unittest.TestCase):
    def record(self, path, collection, stable_id, payload, index=0):
        return KnowledgeRecord(path, collection, index, stable_id, payload)

    def test_unreviewed_record_is_blocked_by_default(self):
        index = KnowledgeIndex([self.record("rhythms.arabic.yaml", "rhythms.arabic", "maqsum", {"name": "Maqsum"})])
        result = index.lookup("rhythm", "maqsum")
        self.assertEqual(result.status, "blocked")
        self.assertIsNone(result.record)
        self.assertIsNotNone(result.candidate)
        self.assertEqual(index.records, ())
        self.assertEqual(len(index.research_records), 1)

    def test_unreviewed_record_can_be_retrieved_for_research_explicitly(self):
        index = KnowledgeIndex([self.record("rhythms.arabic.yaml", "rhythms.arabic", "maqsum", {"name": "Maqsum"})])
        result = index.lookup("rhythm", "maqsum", include_research=True)
        self.assertEqual(result.status, "research_only")
        self.assertIsNotNone(result.record)

    def test_reviewed_record_with_complete_provenance_is_production_accessible(self):
        payload = {
            "name": "Rast",
            "review_status": "approved",
            "provenance": [{"source_id": "book", "locator": "page:1", "license": "permission"}],
        }
        index = KnowledgeIndex([self.record("maqamat.yaml", "maqamat", "rast", payload)])
        result = index.lookup("maqam", "rast")
        self.assertEqual(result.status, "found")
        self.assertTrue(result.record.production_eligible)
        self.assertEqual(index.production_record_count, 1)

    def test_lookup_is_scoped_by_category(self):
        index = KnowledgeIndex([
            self.record("genres/x.yaml", "genres", "common", {"name": "Common"}),
            self.record("rhythms.x.yaml", "rhythms.x", "common", {"name": "Common"}),
        ])
        self.assertEqual(index.lookup("genre", "common", include_research=True).status, "research_only")
        self.assertEqual(index.lookup("rhythm", "common", include_research=True).status, "research_only")
        self.assertEqual(index.lookup("maqam", "common").status, "not_found")

    def test_duplicate_source_ids_are_reported_as_ambiguous(self):
        index = KnowledgeIndex([
            self.record("genres/a.yaml", "genres.a", "same", {"name": "A"}),
            self.record("genres/b.yaml", "genres.b", "same", {"name": "B"}),
        ])
        result = index.lookup("genre", "same", include_research=True)
        self.assertEqual(result.status, "ambiguous")
        self.assertTrue(result.warnings)

    def test_search_requires_explicit_research_access(self):
        index = KnowledgeIndex([self.record("genres/a.yaml", "genres", "arab_pop", {"name": "Arab Pop"})])
        self.assertEqual(index.search("arab"), ())
        self.assertEqual(len(index.search("arab", include_research=True)), 1)

    def test_unknown_records_are_kept_in_research_index(self):
        index = KnowledgeIndex([self.record("notes/manual.yaml", "manual", None, {"note": "keep"})])
        self.assertEqual(len(index.list_records(include_research=True)), 1)
        self.assertEqual(index.list_records(), ())

    def test_exact_envelope_lookup_does_not_bypass_production_gate(self):
        index = KnowledgeIndex([self.record("genres/a.yaml", "genres", "arab_pop", {"name": "Arab Pop"})])
        envelope_id = index.research_records[0].knowledge_id
        self.assertEqual(index.get_by_knowledge_id(envelope_id).status, "blocked")
        self.assertEqual(index.get_by_knowledge_id(envelope_id, include_research=True).status, "research_only")

    def test_invalid_category_is_rejected(self):
        index = KnowledgeIndex([])
        with self.assertRaises(ValueError):
            index.lookup("instruments", "oud")


if __name__ == "__main__":
    unittest.main()
