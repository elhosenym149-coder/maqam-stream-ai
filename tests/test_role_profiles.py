import unittest

from maqam_stream.knowledge_import import KnowledgeRecord
from maqam_stream.role_profiles import ROLE_FIELD_MAP, extract_role_profile
from maqam_stream.source_adapters import adapt_record


class RoleProfileTests(unittest.TestCase):
    def genre_record(self, status="unreviewed"):
        return KnowledgeRecord(
            "styles/fixture.yaml", "styles", 0, "fixture",
            {
                "id": "fixture",
                "names": {"ar": "اختبار", "en": "Fixture"},
                "taxonomy": {"level": "style"},
                "review_status": status,
                "provenance": [{
                    "source_id": "source-fixture",
                    "locator": "fixture:1",
                    "license": "permission",
                }],
                "tempo": {"bpm": {"min": 90, "max": 120}, "feel": ["laid_back"], "swing_ratio": 0.58},
                "rhythms": ["rhythm.one"],
                "melody": {"systems": ["maqam"], "scales": ["rast"]},
                "harmony": {
                    "type": "modal",
                    "progressions": ["rast.progression"],
                    "chord_vocabulary": ["triads"],
                },
                "instruments": [
                    {"role": "percussion", "id": "riq"},
                    {"role": "bass", "id": "bass"},
                    {"role": "melody", "id": "oud"},
                    {"role": "vocal", "id": "voice"},
                ],
                "form": {"sections": ["verse", "chorus"], "bars": {"verse": 8, "chorus": 8}},
                "arrangement": {"rules": ["density rises in chorus"], "density_curve": {"verse": 0.4}},
                "production": {"reverb": "short"},
                "blend": {"compatible": ["arabic.pop"]},
                "notes": ["fixture note"],
            },
        )

    def test_role_field_map_covers_engine_roles(self):
        for role in ("drums", "bass", "harmony", "pad", "melody", "vocal", "production"):
            self.assertIn(role, ROLE_FIELD_MAP)

    def test_drums_profile_filters_instrument_roles_and_preserves_rhythm_refs(self):
        profile = extract_role_profile(
            adapt_record(self.genre_record()), "drums", require_production=False
        )
        self.assertEqual(profile.fields["rhythm_refs"], ("rhythm.one",))
        self.assertEqual(
            [item["id"] for item in profile.fields["instrument_roles"]], ["riq"]
        )
        self.assertEqual(profile.fields["swing_ratio"], 0.58)
        self.assertFalse(profile.production_eligible)

    def test_bass_profile_does_not_take_melody_instruments(self):
        profile = extract_role_profile(
            adapt_record(self.genre_record()), "bass", require_production=False
        )
        self.assertEqual(profile.fields["progression_refs"], ("rast.progression",))
        self.assertEqual(
            [item["id"] for item in profile.fields["instrument_roles"]], ["bass"]
        )

    def test_take_can_select_a_subset_of_role_fields(self):
        profile = extract_role_profile(
            adapt_record(self.genre_record()),
            "harmony",
            take="progression_refs,harmony_type",
            require_production=False,
        )
        self.assertEqual(set(profile.fields), {"progression_refs", "harmony_type"})

    def test_take_rejects_fields_outside_role_map(self):
        with self.assertRaisesRegex(ValueError, "unknown"):
            extract_role_profile(
                adapt_record(self.genre_record()),
                "drums",
                take="maqam_refs",
                require_production=False,
            )

    def test_unreviewed_role_profile_is_blocked_for_production(self):
        with self.assertRaisesRegex(ValueError, "not production eligible"):
            extract_role_profile(adapt_record(self.genre_record()), "drums")

    def test_unknown_role_requires_an_explicit_field_map(self):
        with self.assertRaisesRegex(ValueError, "unsupported role"):
            extract_role_profile(
                adapt_record(self.genre_record()), "strings", require_production=False
            )


if __name__ == "__main__":
    unittest.main()
