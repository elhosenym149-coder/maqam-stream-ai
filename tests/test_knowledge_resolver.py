import unittest

from maqam_stream.knowledge_import import KnowledgeRecord
from maqam_stream.knowledge_index import KnowledgeIndex
from maqam_stream.knowledge_resolver import resolve_maqam


class MaqamResolverTests(unittest.TestCase):
    def record(self, stable_id, payload):
        return KnowledgeRecord("maqamat.yaml", "maqamat", 0, stable_id, payload)

    def test_without_index_uses_starter_seed_explicitly(self):
        resolved = resolve_maqam("rast")
        self.assertEqual(resolved.source, "starter_seed")
        self.assertEqual(resolved.definition.intervals_cents, (0, 200, 350, 500, 700, 900, 1050))
        self.assertTrue(any("starter maqam seed" in warning for warning in resolved.warnings))

    def test_unreviewed_source_is_blocked_and_seed_is_used(self):
        index = KnowledgeIndex([self.record("rast", {
            "name": {"en": "Rast"}, "cents": [0, 200, 350, 500, 700, 900, 1050, 1200],
            "ajnas": [], "alt_upper": [], "tonic_default": "C", "microtonal": True,
        })])
        resolved = resolve_maqam("rast", index)
        self.assertEqual(resolved.source, "starter_seed")
        self.assertTrue(any("research-only" in warning for warning in resolved.warnings))

    def test_reviewed_source_scale_is_used_and_octave_endpoint_removed(self):
        index = KnowledgeIndex([self.record("rast", {
            "name": {"en": "Rast Reviewed"},
            "cents": [0, 200, 350, 500, 700, 900, 1050, 1200],
            "ajnas": [], "alt_upper": [], "tonic_default": "C", "microtonal": True,
            "review_status": "approved",
            "provenance": [{"source_id": "book", "locator": "page:12", "license": "permission"}],
        })])
        resolved = resolve_maqam("rast", index)
        self.assertEqual(resolved.source, "reviewed_source")
        self.assertEqual(resolved.definition.name, "Rast Reviewed")
        self.assertEqual(resolved.definition.intervals_cents, (0, 200, 350, 500, 700, 900, 1050))
        self.assertIsNotNone(resolved.source_knowledge_id)
        self.assertEqual(resolved.warnings, ())

    def test_invalid_reviewed_scale_falls_back_without_guessing(self):
        index = KnowledgeIndex([self.record("rast", {
            "name": {"en": "Rast"}, "cents": [0, 200, 200, 500, 700, 900, 1050, 1200],
            "ajnas": [], "alt_upper": [], "tonic_default": "C", "microtonal": True,
            "review_status": "approved",
            "provenance": [{"source_id": "book", "locator": "page:12", "license": "permission"}],
        })])
        resolved = resolve_maqam("rast", index)
        self.assertEqual(resolved.source, "starter_seed")
        self.assertTrue(any("engine-safe cents validation" in warning for warning in resolved.warnings))

    def test_unknown_id_without_valid_source_fails_clearly(self):
        with self.assertRaisesRegex(ValueError, "Unknown maqam"):
            resolve_maqam("not-a-maqam")


if __name__ == "__main__":
    unittest.main()
