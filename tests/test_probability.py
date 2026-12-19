import unittest

from maqam_stream.probability import (
    ConditionalRule,
    WeightedCandidate,
    resolve_weighted_choice,
)


class ProbabilityEngineTests(unittest.TestCase):
    def test_same_seed_and_inputs_reproduce_exact_choice_and_trace(self):
        candidates = [
            WeightedCandidate("b", 0.3),
            WeightedCandidate("a", 0.7),
        ]
        first = resolve_weighted_choice(candidates, seed=1234)
        second = resolve_weighted_choice(candidates, seed=1234)
        self.assertEqual(first, second)
        self.assertEqual(first.seed, 1234)
        self.assertAlmostEqual(sum(item.probability for item in first.trace), 1.0)

    def test_candidate_input_order_does_not_change_result(self):
        a = WeightedCandidate("a", 0.25)
        b = WeightedCandidate("b", 0.75)
        self.assertEqual(
            resolve_weighted_choice((a, b), seed=91),
            resolve_weighted_choice((b, a), seed=91),
        )

    def test_conditional_rule_changes_only_target_candidate_weights(self):
        candidates = (
            WeightedCandidate("trap", 1.0),
            WeightedCandidate("afrobeats", 1.0),
            WeightedCandidate("mahraganat", 1.0),
        )
        rules = (ConditionalRule(
            "chorus-prefers-trap",
            "section",
            "chorus",
            4.0,
            candidate_ids=("trap",),
        ),)
        result = resolve_weighted_choice(
            candidates, seed=5, context={"section": "chorus"}, rules=rules
        )
        weights = {item.candidate_id: item.adjusted_weight for item in result.trace}
        self.assertEqual(weights, {"afrobeats": 1.0, "mahraganat": 1.0, "trap": 4.0})
        self.assertEqual(result.triggered_rules, ("chorus-prefers-trap",))

    def test_nonmatching_conditional_does_not_change_weights(self):
        candidates = (WeightedCandidate("a", 1.0), WeightedCandidate("b", 3.0))
        rule = ConditionalRule("only-chorus", "section", "chorus", 10.0, ("a",))
        result = resolve_weighted_choice(
            candidates, seed=5, context={"section": "verse"}, rules=(rule,)
        )
        self.assertEqual(result.triggered_rules, ())
        self.assertEqual([item.probability for item in result.trace], [0.25, 0.75])

    def test_hard_ineligible_candidates_are_removed_before_sampling(self):
        result = resolve_weighted_choice(
            (
                WeightedCandidate("blocked", 1000.0, eligible=False),
                WeightedCandidate("valid", 1.0, eligible=True),
            ),
            seed=2,
        )
        self.assertEqual(result.chosen_id, "valid")
        self.assertEqual(result.trace[0].probability, 0.0)

    def test_zero_weight_mass_fails_instead_of_fallback_guess(self):
        with self.assertRaisesRegex(ValueError, "no positive eligible probability mass"):
            resolve_weighted_choice(
                (WeightedCandidate("a", 1.0),),
                seed=1,
                context={"mode": "strict"},
                rules=(ConditionalRule("zero", "mode", "strict", 0.0),),
            )

    def test_duplicate_candidate_ids_rejected(self):
        with self.assertRaisesRegex(ValueError, "unique"):
            resolve_weighted_choice(
                (WeightedCandidate("a", 1), WeightedCandidate("a", 2)), seed=1
            )

    def test_boolean_seed_is_not_an_integer_seed(self):
        with self.assertRaisesRegex(ValueError, "integer"):
            resolve_weighted_choice((WeightedCandidate("a", 1),), seed=True)

    def test_hard_eligibility_blocks_all_candidates(self):
        with self.assertRaisesRegex(ValueError, "all candidates are blocked"):
            resolve_weighted_choice(
                (WeightedCandidate("a", 1, False),), seed=1
            )

    def test_nested_candidate_attributes_are_frozen(self):
        candidate = WeightedCandidate("a", 1, attributes={"meta": {"roles": ["bass"]}})
        with self.assertRaises(TypeError):
            candidate.attributes["meta"]["roles"] = ()


if __name__ == "__main__":
    unittest.main()
