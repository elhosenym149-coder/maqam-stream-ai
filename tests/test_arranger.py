import unittest

from maqam_stream.arranger import arrange_from_role_profiles
from maqam_stream.engine import BoundRoleProfile
from maqam_stream.probability import ConditionalRule
from maqam_stream.role_profiles import RoleProfile


def bound_profile(section="verse"):
    profile = RoleProfile(
        role="drums",
        source_record_id="knowledge:style:afro",
        source_style_id="afro",
        review_status="approved",
        production_eligible=True,
        fields={
            "instrument_roles": (
                {"id": "drum_kit", "role": "percussion", "importance": "core", "techniques": ["rim"]},
                {"id": "conga", "role": "percussion", "importance": "common", "techniques": ["open_tone"]},
                {"id": "shaker", "role": "percussion", "importance": "optional", "techniques": []},
                {"id": "oud", "role": "melody", "importance": "core", "techniques": []},
            )
        },
        missing_fields=(),
        take="default",
    )
    return BoundRoleProfile(
        section=section,
        role="drums",
        style_id="afro",
        take="default",
        mixture_weight=1.0,
        influence_strength=0.8,
        profile=profile,
    )


class ArrangerTests(unittest.TestCase):
    def test_core_instruments_are_included_and_other_roles_are_filtered(self):
        plan = arrange_from_role_profiles(
            (bound_profile(),), energy_by_section={"verse": 0.5}, seed=11
        )
        self.assertEqual(
            [item.instrument_id for item in plan.assignments if item.selected],
            ["drum_kit"],
        )
        self.assertTrue(any(item.code == "ARRANGER_MISSING_OPTIONAL_PROBABILITY" for item in plan.diagnostics))

    def test_common_and_optional_require_explicit_probabilities(self):
        plan = arrange_from_role_profiles(
            (bound_profile(),),
            energy_by_section={"verse": 0.5},
            seed=11,
            probability_overrides={"conga": 1.0, "shaker": 0.0},
        )
        selected = {item.instrument_id for item in plan.assignments if item.selected}
        self.assertEqual(selected, {"drum_kit", "conga"})

    def test_conditional_rules_change_inclusion_probability_and_are_seeded(self):
        rule = ConditionalRule(
            "chorus-lift", "section", "chorus", 4.0, candidate_ids=("include",)
        )
        profile = bound_profile("chorus")
        args = dict(
            role_profiles=(profile,),
            energy_by_section={"chorus": 0.9},
            seed=123,
            probability_overrides={"conga": 0.2, "shaker": 0.1},
            conditionals=(rule,),
        )
        first = arrange_from_role_profiles(**args)
        second = arrange_from_role_profiles(**args)
        self.assertEqual(first, second)
        conga = next(item for item in first.assignments if item.instrument_id == "conga")
        self.assertGreater(conga.inclusion_probability, 0.2)
        self.assertEqual(conga.reason, "conditional_weighted_choice")

    def test_user_overrides_can_force_common_or_mute_core(self):
        plan = arrange_from_role_profiles(
            (bound_profile(),),
            energy_by_section={"verse": 0.5},
            seed=1,
            user_overrides={
                ("verse", "drums", "conga"): True,
                ("verse", "drums", "drum_kit"): False,
            },
        )
        selected = {item.instrument_id for item in plan.assignments if item.selected}
        self.assertEqual(selected, {"conga"})
        self.assertTrue(all(
            item.reason == "user_override"
            for item in plan.assignments
            if item.instrument_id in {"conga", "drum_kit"}
        ))

    def test_section_limited_instrument_is_only_assigned_to_named_sections(self):
        profile = RoleProfile(
            "drums", "knowledge:style", "style", "approved", True,
            {"instrument_roles": (
                {"id": "tambourine", "role": "percussion", "importance": "core", "sections": ["chorus"]},
            )},
            (), "default",
        )
        bound = BoundRoleProfile("verse", "drums", "style", "default", 1, 1, profile)
        plan = arrange_from_role_profiles(
            (bound,), energy_by_section={"verse": 0.5}, seed=1
        )
        self.assertEqual(plan.assignments, ())

    def test_duplicate_instrument_across_sources_is_reported_not_silently_merged(self):
        first = bound_profile("verse")
        second = BoundRoleProfile(
            section="verse", role="drums", style_id="another-style",
            take="default", mixture_weight=0.5, influence_strength=0.7,
            profile=RoleProfile(
                "drums", "knowledge:another", "another-style", "approved", True,
                {"instrument_roles": (
                    {"id": "drum_kit", "role": "percussion", "importance": "core", "techniques": ["brush"]},
                )}, (), "default",
            ),
        )
        plan = arrange_from_role_profiles(
            (first, second), energy_by_section={"verse": 0.5}, seed=1
        )
        self.assertEqual(
            len([item for item in plan.assignments if item.instrument_id == "drum_kit"]), 2
        )
        self.assertTrue(any(
            item.code == "ARRANGER_DUPLICATE_SOURCE_CONTRIBUTIONS"
            for item in plan.diagnostics
        ))

    def test_unknown_probability_override_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown instruments"):
            arrange_from_role_profiles(
                (bound_profile(),),
                energy_by_section={"verse": 0.5},
                seed=1,
                probability_overrides={"unknown": 0.5},
            )

    def test_missing_energy_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "missing explicit section energy"):
            arrange_from_role_profiles((bound_profile(),), energy_by_section={}, seed=1)

    def test_invalid_importance_is_rejected(self):
        profile = RoleProfile(
            "drums", "knowledge:style", "style", "approved", True,
            {"instrument_roles": (
                {"id": "unknown", "role": "percussion", "importance": "sometimes"},
            )},
            (), "default",
        )
        bound = BoundRoleProfile("verse", "drums", "style", "default", 1, 1, profile)
        with self.assertRaisesRegex(ValueError, "unknown instrument importance"):
            arrange_from_role_profiles(
                (bound,), energy_by_section={"verse": 0.5}, seed=1
            )


if __name__ == "__main__":
    unittest.main()
