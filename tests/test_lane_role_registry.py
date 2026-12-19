import unittest

from maqam_stream.lane_role_registry import LaneRoleMapping, resolve_lane_role


class LaneRoleRegistryTests(unittest.TestCase):
    def test_unknown_lane_is_not_guessed(self):
        result = resolve_lane_role("bass_303", [])
        self.assertEqual(result.status, "not_found")
        self.assertIsNone(result.canonical_role)

    def test_research_mapping_is_not_production_eligible(self):
        mapping = LaneRoleMapping("tabla_theka", "percussion")
        result = resolve_lane_role("tabla_theka", [mapping])
        self.assertEqual(result.status, "research_only")
        self.assertIsNone(result.canonical_role)

    def test_approved_mapping_requires_provenance_and_confidence(self):
        mapping = LaneRoleMapping(
            "kick", "drums", "approved", provenance="review:rhythm-panel-01", confidence=0.99
        )
        result = resolve_lane_role("kick", [mapping])
        self.assertEqual(result.status, "found")
        self.assertEqual(result.canonical_role, "drums")

    def test_reviewed_but_not_approved_is_blocked_from_production(self):
        mapping = LaneRoleMapping(
            "snare", "drums", "reviewed", provenance="review:panel-02", confidence=0.9
        )
        self.assertEqual(resolve_lane_role("snare", [mapping]).status, "research_only")
        self.assertEqual(
            resolve_lane_role("snare", [mapping], require_production=False).status,
            "found",
        )

    def test_duplicate_exact_aliases_are_ambiguous(self):
        mappings = [
            LaneRoleMapping("bass", "bass", "approved", "source:a", 0.9),
            LaneRoleMapping("bass", "percussion", "approved", "source:b", 0.8),
        ]
        result = resolve_lane_role("bass", mappings)
        self.assertEqual(result.status, "ambiguous")
        self.assertIsNone(result.canonical_role)

    def test_blocked_alias_cannot_be_used(self):
        mapping = LaneRoleMapping("kick_or_calabash", "drums", "blocked", "review:conflict", 0.2)
        self.assertEqual(resolve_lane_role("kick_or_calabash", [mapping]).status, "blocked")

    def test_invalid_role_and_confidence_are_rejected(self):
        with self.assertRaises(ValueError):
            LaneRoleMapping("foo", "unknown-role")
        with self.assertRaises(ValueError):
            LaneRoleMapping("foo", "bass", "approved", "review:1", 1.5)
        with self.assertRaises(ValueError):
            LaneRoleMapping("foo", "bass", "approved", 123, 0.9)


if __name__ == "__main__":
    unittest.main()
