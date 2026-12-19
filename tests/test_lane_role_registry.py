import unittest

from maqam_stream.knowledge_import import KnowledgeRecord
from maqam_stream.lane_role_registry import (
    LaneRoleMapping,
    collect_lane_review_inventory,
    resolve_lane_role,
)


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


    def test_lane_inventory_preserves_library_context_and_never_guesses_roles(self):
        records = [
            KnowledgeRecord(
                "maqam-daw/rhythms.african.yaml", "rhythms.african", 0,
                "highlife", {"lanes": {"guitar_pick": "X.X.", "kick": "K..."}},
            ),
            KnowledgeRecord(
                "maqam-daw/rhythms.african.yaml", "rhythms.african", 1,
                "afrobeat", {"lanes": {"guitar_pick": ".XX.", "kick": "K.K."}},
            ),
            KnowledgeRecord(
                "maqam-daw/rhythms.rock.yaml", "rhythms.rock", 0,
                "rock", {"lanes": {"guitar_pick": "XXXX"}},
            ),
        ]
        inventory = collect_lane_review_inventory(records)
        self.assertEqual(len(inventory), 3)
        african_guitar = next(
            item for item in inventory
            if item.source_path.endswith("rhythms.african.yaml")
            and item.source_lane == "guitar_pick"
        )
        self.assertEqual(african_guitar.pattern_ids, ("afrobeat", "highlife"))
        self.assertEqual(african_guitar.observed_symbols, (".", "X"))
        self.assertFalse(hasattr(african_guitar, "canonical_role"))


    def test_same_lane_label_can_have_library_scoped_meanings(self):
        mappings = [
            LaneRoleMapping(
                "bass", "bass", "approved", "review:african", 0.95,
                source_path="maqam-daw/rhythms.african.yaml",
            ),
            LaneRoleMapping(
                "bass", "harmony", "approved", "review:jazz", 0.9,
                source_path="maqam-daw/rhythms.jazz.yaml",
            ),
        ]
        african = resolve_lane_role(
            "bass", mappings, source_path="maqam-daw/rhythms.african.yaml"
        )
        jazz = resolve_lane_role(
            "bass", mappings, source_path="maqam-daw/rhythms.jazz.yaml"
        )
        unscoped = resolve_lane_role("bass", mappings)
        self.assertEqual(african.canonical_role, "bass")
        self.assertEqual(jazz.canonical_role, "harmony")
        self.assertEqual(unscoped.status, "not_found")


if __name__ == "__main__":
    unittest.main()
