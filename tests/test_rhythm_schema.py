import unittest

from maqam_stream.rhythm_schema import validate_rhythm_record


VALID = {
    "schema_version": "1.0",
    "rhythm_id": "example-cycle-unreviewed",
    "name": "Example cycle (unreviewed)",
    "name_ar": "نموذج غير معتمد",
    "meter": {"numerator": 4, "denominator": 4},
    "subdivisions_per_beat": 2,
    "strokes": [
        {"position": 0, "sound": "dum", "accent": "strong"},
        {"position": 2, "sound": "tak", "accent": "medium"},
        {"position": 4, "sound": "dum", "accent": "weak"},
    ],
    "variant_labels": [],
    "tempo_range_bpm": None,
    "provenance": [
        {"source_id": "placeholder", "title": "Source required",
         "locator": "https://example.invalid/rhythm", "license": "unknown"}
    ],
    "confidence": 0.0,
    "review_status": "unreviewed",
}


class RhythmSchemaTests(unittest.TestCase):
    def test_valid_record_is_returned_as_copy(self):
        result = validate_rhythm_record(VALID)
        self.assertEqual(result, VALID)
        self.assertIsNot(result, VALID)

    def test_rejects_stroke_outside_cycle(self):
        bad = {**VALID, "strokes": [{"position": 8, "sound": "dum", "accent": "strong"}]}
        with self.assertRaises(ValueError):
            validate_rhythm_record(bad)

    def test_rejects_unknown_stroke_sound(self):
        bad = {**VALID, "strokes": [{"position": 0, "sound": "clap", "accent": "strong"}]}
        with self.assertRaises(ValueError):
            validate_rhythm_record(bad)

    def test_rejects_invalid_meter(self):
        bad = {**VALID, "meter": {"numerator": 4, "denominator": 3}}
        with self.assertRaises(ValueError):
            validate_rhythm_record(bad)

    def test_rejects_invalid_tempo_range(self):
        bad = {**VALID, "tempo_range_bpm": {"min": 130, "max": 90}}
        with self.assertRaises(ValueError):
            validate_rhythm_record(bad)

    def test_requires_traceable_provenance_fields(self):
        bad = {**VALID, "provenance": [{"source_id": "x", "title": "y"}]}
        with self.assertRaises(ValueError):
            validate_rhythm_record(bad)


if __name__ == "__main__":
    unittest.main()
