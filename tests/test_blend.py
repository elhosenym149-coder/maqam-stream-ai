import unittest

from maqam_stream.blend import (
    BlendCompatibilityRule,
    BlendRuleBook,
    resolve_blend_cell,
    resolve_style_blend,
)
from maqam_stream.orchestration import SongBrief, SourceChoice, SourceMap, resolve_source_cell


class BlendEngineTests(unittest.TestCase):
    def setUp(self):
        self.brief = SongBrief(
            "Blend test", ("a", "b"), ("drums",), ("verse",), 7, "fixture-v1"
        )
        self.source_map = SourceMap(defaults={"drums": (
            SourceChoice("a", mixture_weight=3.0, influence_strength=0.8),
            SourceChoice("b", mixture_weight=1.0, influence_strength=0.5),
        )})

    def test_reviewed_pair_rule_resolves_without_collapsing_weight_semantics(self):
        rulebook = BlendRuleBook((BlendCompatibilityRule(
            "a", "b", 0.82, True, "approved", "review:blend-a-b"
        ),))
        cells = resolve_style_blend(self.source_map, self.brief, rulebook)
        self.assertEqual(len(cells), 1)
        self.assertEqual(cells[0].pair_decisions[0].compatibility, 0.82)
        self.assertEqual(cells[0].sources.sources[0].mixture_weight, 0.75)
        self.assertEqual(cells[0].sources.sources[0].influence_strength, 0.8)

    def test_missing_pair_rule_fails_closed_by_default(self):
        cell = resolve_source_cell(self.source_map, "verse", "drums")
        with self.assertRaisesRegex(ValueError, "No explicit compatibility rule"):
            resolve_blend_cell(cell, BlendRuleBook(()))

    def test_missing_pair_rule_can_be_reported_without_guessing(self):
        cell = resolve_source_cell(self.source_map, "verse", "drums")
        result = resolve_blend_cell(
            cell, BlendRuleBook(()), require_complete_rules=False
        )
        self.assertEqual(result.pair_decisions, ())
        self.assertEqual(result.diagnostics[0].code, "BLEND_RULE_MISSING")

    def test_unreviewed_rule_is_not_accepted_for_production(self):
        cell = resolve_source_cell(self.source_map, "verse", "drums")
        rules = BlendRuleBook((BlendCompatibilityRule(
            "a", "b", 0.9, True, "research_only", "research:1"
        ),))
        with self.assertRaisesRegex(ValueError, "not reviewed/approved"):
            resolve_blend_cell(cell, rules)

    def test_incompatible_pair_fails_closed(self):
        cell = resolve_source_cell(self.source_map, "verse", "drums")
        rules = BlendRuleBook((BlendCompatibilityRule(
            "a", "b", 0.1, False, "approved", "review:conflict"
        ),))
        with self.assertRaisesRegex(ValueError, "marked incompatible"):
            resolve_blend_cell(cell, rules)

    def test_duplicate_pair_rules_rejected_even_if_order_reversed(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            BlendRuleBook((
                BlendCompatibilityRule("a", "b", 0.8, True, "approved", "one"),
                BlendCompatibilityRule("b", "a", 0.9, True, "approved", "two"),
            ))


if __name__ == "__main__":
    unittest.main()
