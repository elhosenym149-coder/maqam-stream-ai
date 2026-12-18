import unittest

from maqam_stream.harmony_source import (
    normalize_source_chord,
    normalize_source_progression,
    parse_chord_symbol,
)


class HarmonySourceNormalizationTests(unittest.TestCase):
    def test_chord_semitones_are_exposed_as_unapproved_candidates(self):
        record = normalize_source_chord("maj", {
            "name": {"ar": "كبير", "en": "Major"}, "semitones": [0, 4, 7]
        })
        self.assertEqual(record["candidate_intervals_cents"], [0, 400, 700])
        self.assertEqual(record["mapping_status"], "candidate_only_requires_expert_review")
        self.assertTrue(record["review_required"])

    def test_invalid_chord_array_is_not_converted(self):
        record = normalize_source_chord("bad", {"semitones": [0, 4, 4]})
        self.assertIsNone(record["candidate_intervals_cents"])
        self.assertEqual(record["mapping_status"], "unresolved_invalid_semitone_array")

    def test_symbol_parser_preserves_accidental_degree_suffix_and_repeat(self):
        parsed = parse_chord_symbol("#ivdim7")
        self.assertEqual(parsed["accidental"], "#")
        self.assertEqual(parsed["roman_degree"], "iv")
        self.assertEqual(parsed["quality_extension_suffix_source"], "dim7")
        self.assertEqual(parsed["parse_status"], "symbolic_unresolved")
        repeated = parse_chord_symbol("im7x8")
        self.assertEqual(repeated["quality_extension_suffix_source"], "m7")
        self.assertEqual(repeated["repeat_count_source"], 8)

    def test_source_progression_keeps_units_without_inventing_durations(self):
        result = normalize_source_progression("so_what_form", {
            "name": {"en": "So What"}, "bars": ["im7x8", "bIIm7x8", "im7x8"],
            "verify": True, "notes": "Simplified form"
        })
        self.assertEqual(len(result["source_units"]), 3)
        self.assertEqual(result["source_units"][0]["tokens"][0]["roman_degree"], "i")
        self.assertEqual(result["source_units"][1]["tokens"][0]["accidental"], "b")
        self.assertEqual(result["source_units"][0]["tokens"][0]["repeat_count_source"], 8)
        self.assertNotIn("duration_quarters", result["source_units"][0])
        self.assertTrue(result["review_required"])
        self.assertTrue(result["verify_source"])

    def test_unrecognized_symbol_is_preserved_as_unresolved(self):
        parsed = parse_chord_symbol("not-a-chord")
        self.assertEqual(parsed["raw"], "not-a-chord")
        self.assertEqual(parsed["parse_status"], "unresolved")


if __name__ == "__main__":
    unittest.main()
