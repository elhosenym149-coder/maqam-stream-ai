import unittest

from maqam_stream.knowledge_import import KnowledgeRecord
from maqam_stream.scale import adapt_scale_definition, build_scale_pitch_table
from maqam_stream.source_adapters import adapt_record


class SourceScaleTests(unittest.TestCase):
    def pelog_record(self):
        return KnowledgeRecord(
            "maqam-daw/maqamat.yaml", "maqamat", 0, "pelog_approx",
            {
                "name": {"ar": "بيلوج (تقريبي)", "en": "Pelog (approximate)"},
                "cents": [0, 120, 270, 540, 670, 800, 950, 1200],
                "microtonal": True,
                "verify": True,
                "todo": "Each gamelan has its own intonation; these are averages.",
            },
        )

    def test_approximate_microtonal_scale_is_preserved_exactly_for_research(self):
        adapted = adapt_record(self.pelog_record())
        scale = adapt_scale_definition(adapted, require_production=False)
        self.assertEqual(scale.scale_id, "pelog_approx")
        self.assertEqual(scale.cents_with_octave, (0, 120, 270, 540, 670, 800, 950, 1200))
        self.assertTrue(scale.microtonal)
        self.assertEqual(scale.review_status, "unreviewed")
        self.assertFalse(scale.production_eligible)
        self.assertTrue(scale.verify_source)
        self.assertIn("intonation", scale.todo_source)

    def test_research_scale_builds_unrounded_pitch_table(self):
        scale = adapt_scale_definition(
            adapt_record(self.pelog_record()), require_production=False
        )
        table = build_scale_pitch_table(
            scale, 60, octaves=1, require_production=False
        )
        self.assertEqual(
            table.pitches_cents,
            (6000, 6120, 6270, 6540, 6670, 6800, 6950, 7200),
        )
        self.assertFalse(table.production_eligible)

    def test_unreviewed_approximate_scale_is_blocked_in_production(self):
        adapted = adapt_record(self.pelog_record())
        with self.assertRaisesRegex(ValueError, "not production eligible"):
            adapt_scale_definition(adapted, require_production=True)

    def test_production_pitch_table_rejects_research_only_scale(self):
        scale = adapt_scale_definition(
            adapt_record(self.pelog_record()), require_production=False
        )
        with self.assertRaisesRegex(ValueError, "not production eligible"):
            build_scale_pitch_table(scale, 60, require_production=True)

    def test_scale_requires_explicit_octave_endpoint(self):
        adapted = adapt_record(self.pelog_record())
        from maqam_stream.scale import ScaleDefinition
        with self.assertRaisesRegex(ValueError, "octave endpoint"):
            ScaleDefinition(
                "bad", "Bad", (0, 200, 400), False, "approved", True, "source"
            )

    def test_scale_root_and_octave_range_are_checked(self):
        scale = adapt_scale_definition(
            adapt_record(self.pelog_record()), require_production=False
        )
        with self.assertRaisesRegex(ValueError, "exceeds MIDI pitch range"):
            build_scale_pitch_table(scale, 120, octaves=1, require_production=False)


if __name__ == "__main__":
    unittest.main()
