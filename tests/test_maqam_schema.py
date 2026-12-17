import unittest

from maqam_stream.maqam_schema import validate_maqam_record


VALID = {
    "schema_version": "1.0",
    "maqam_id": "example-unreviewed",
    "name": "Example (unreviewed)",
    "tuning_variants": [
        {"id": "variant-a", "intervals_cents": [0, 200, 350, 500, 700, 900, 1050]}
    ],
    "ajnas": [{"id": "lower-example", "degrees": [0, 1, 2, 3]}],
    "sayr": [{"id": "path-a", "degrees": [0, 1, 2, 3, 2, 1, 0]}],
    "ghamm az_degree": 4,
    "cadences": [{"id": "cadence-a", "degrees": [2, 1, 0]}],
    "ornaments": [{"id": "ornament-placeholder", "description": "Unspecified placeholder"}],
    "provenance": [
        {"source_id": "source-placeholder", "title": "Source to be supplied",
         "locator": "https://example.invalid/source", "license": "unknown"}
    ],
    "confidence": 0.0,
    "review_status": "unreviewed",
}


class MaqamSchemaTests(unittest.TestCase):
    def test_valid_record_is_returned_as_copy(self):
        result = validate_maqam_record(VALID)
        self.assertEqual(result, VALID)
        self.assertIsNot(result, VALID)

    def test_missing_provenance_rejected(self):
        bad = dict(VALID)
        bad.pop("provenance")
        with self.assertRaises(ValueError):
            validate_maqam_record(bad)

    def test_intervals_must_start_at_tonic(self):
        bad = {**VALID, "tuning_variants": [
            {"id": "variant-a", "intervals_cents": [10, 200, 350, 500, 700, 900, 1050]}
        ]}
        with self.assertRaises(ValueError):
            validate_maqam_record(bad)

    def test_intervals_must_be_strictly_increasing(self):
        bad = {**VALID, "tuning_variants": [
            {"id": "variant-a", "intervals_cents": [0, 200, 200, 500, 700, 900, 1050]}
        ]}
        with self.assertRaises(ValueError):
            validate_maqam_record(bad)

    def test_sayr_degree_must_exist(self):
        bad = {**VALID, "sayr": [{"id": "bad", "degrees": [0, 1, 9]}]}
        with self.assertRaises(ValueError):
            validate_maqam_record(bad)

    def test_ghamm az_degree_must_exist(self):
        bad = {**VALID, "ghamm az_degree": 9}
        with self.assertRaises(ValueError):
            validate_maqam_record(bad)

    def test_confidence_is_bounded(self):
        bad = {**VALID, "confidence": 1.2}
        with self.assertRaises(ValueError):
            validate_maqam_record(bad)


if __name__ == "__main__":
    unittest.main()
