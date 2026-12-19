import unittest
from maqam_stream.knowledge_import import KnowledgeRecord
from maqam_stream.source_adapters import adapt_record, adapt_records, group_by_category

class SourceAdapterTests(unittest.TestCase):
    def record(self, path, collection, stable_id, payload, index=0):
        return KnowledgeRecord(path, collection, index, stable_id, payload)

    def test_classifies_five_knowledge_families(self):
        examples = [
            (self.record("genres/pop.yaml", "genres", "pop", {"genre_id": "pop", "name": "Pop"}), "genre"),
            (self.record("rhythms.arabic.yaml", "rhythms.arabic", "maqsum", {"steps": 8}), "rhythm"),
            (self.record("maqamat.yaml", "maqamat", "rast", {"intervals": [0, 200, 350]}), "maqam"),
            (self.record("harmony/progressions.yaml", "progressions", "p1", {"degrees": [1, 5, 6, 4]}), "harmony"),
            (self.record("arrangements/pop.yaml", "arrangements", "a1", {"sections": []}), "arrangement"),
        ]
        for source, expected in examples:
            with self.subTest(expected=expected):
                self.assertEqual(adapt_record(source).category, expected)

    def test_genre_identity_wins_over_nested_arrangement_fields(self):
        source = self.record("genre-cards/pop.yaml", "genres", "pop", {"genre_id": "pop", "sections": [{"name": "verse"}]})
        self.assertEqual(adapt_record(source).category, "genre")

    def test_genre_profile_maps_source_fields_without_dropping_raw_payload(self):
        source = self.record("styles/muwashshah.yaml", "styles", "muwashshah", {
            "id": "muwashshah",
            "names": {"ar": "موشح", "en": "Muwashshah", "aliases": ["موشحات"]},
            "taxonomy": {"level": "subgenre", "parent": "arabic.classical_forms"},
            "tempo": {"bpm": {"min": 50, "max": 140, "typical": 90}, "feel": ["straight"], "swing_ratio": 0.5},
            "meter": ["10/8", "7/8"],
            "rhythms": [{"ref": "samai_thaqil", "weight": 0.3}],
            "melody": {"systems": ["maqam"], "scales": [{"ref": "rast", "weight": 0.2}]},
            "harmony": {"type": "heterophony", "progressions": [], "chord_vocabulary": []},
            "instruments": [{"id": "oud", "role": "melodic"}],
            "form": {"sections": ["dawr", "khana"], "bars": {"dawr": 8}},
            "arrangement": {"rules": ["rule one"], "density_curve": {"dawr": 0.7}},
            "conditionals": [{"if": {"section": "khana"}, "then": {"register": "up"}}],
            "origin": {"region": "Egypt"}, "mixes": ["hybrid"],
            "verify": True, "notes": "review note",
            "production": {"effects": ["natural_reverb"]},
            "blend": {"flexible": ["tempo"]},
            "references": {"artists": ["artist"]},
        })
        adapted = adapt_record(source)
        profile = adapted.normalized_fields
        self.assertEqual(profile["name_en"], "Muwashshah")
        self.assertEqual(profile["tempo_typical_bpm"], 90)
        self.assertEqual(profile["rhythm_refs"][0]["ref"], "samai_thaqil")
        self.assertEqual(profile["maqam_refs"][0]["ref"], "rast")
        self.assertEqual(profile["instrument_roles"][0]["role"], "melodic")
        self.assertEqual(profile["form_bars_source"], {"dawr": 8})
        self.assertEqual(profile["density_curve_source"], {"dawr": 0.7})
        self.assertEqual(profile["origin_source"], {"region": "Egypt"})
        self.assertEqual(profile["mixes_source"], ["hybrid"])
        self.assertTrue(profile["verify_source"])
        self.assertEqual(profile["notes_source"], "review note")
        self.assertEqual(profile["meter_source"], ["10/8", "7/8"])
        self.assertEqual(profile["tempo_source"]["bpm"]["typical"], 90)
        self.assertTrue(profile["arrangement_rules_review_required"])
        self.assertTrue(profile["conditionals_review_required"])
        self.assertTrue(profile["instrument_ids_review_required"])
        self.assertEqual(adapted.source_payload["arrangement"]["rules"], ["rule one"])

    def test_rhythm_profile_preserves_uninterpreted_stroke_skeleton(self):
        source = self.record("rhythms.arabic.yaml", "rhythms.arabic", "maqsum", {
            "name": {"ar": "مقسوم", "en": "Maqsum"}, "meter": "4/4", "steps_per_bar": 8,
            "skeleton": "DT.TD.T.", "fill_variants": ["DTkTDkTk"], "tempo_range": [70, 140],
            "grid": "sixteenth", "lanes": {"kick": "K...K...", "bass": "BbBbBbBb"},
            "notes": "source note", "todo": "needs review", "verify": True,
            "feel": "straight", "swing_ratio": 0.5,
        })
        profile = adapt_record(source).normalized_fields
        self.assertEqual(profile["meter_numerator"], 4)
        self.assertEqual(profile["meter_denominator"], 4)
        self.assertEqual(profile["skeleton_source"], "DT.TD.T.")
        self.assertEqual(profile["fill_variants_source"], ["DTkTDkTk"])
        self.assertEqual(profile["grid_source"], "sixteenth")
        self.assertEqual(profile["lanes_source"], {"kick": "K...K...", "bass": "BbBbBbBb"})
        self.assertEqual(profile["tempo_range_source"], [70, 140])
        self.assertEqual(profile["notes_source"], "source note")
        self.assertEqual(profile["todo_source"], "needs review")
        self.assertTrue(profile["verify_source"])
        self.assertEqual(profile["feel_source"], "straight")
        self.assertEqual(profile["swing_ratio_source"], 0.5)
        self.assertTrue(profile["stroke_alphabet_review_required"])
        self.assertTrue(profile["grid_review_required"])
        self.assertTrue(profile["lanes_review_required"])

    def test_maqam_profile_preserves_octave_endpoint_and_degree_ambiguity(self):
        source = self.record("maqamat.yaml", "maqamat", "rast", {
            "name": {"ar": "راست", "en": "Rast"}, "cents": [0, 200, 350, 500, 700, 900, 1050, 1200],
            "ajnas": [{"jins": "rast", "degree": 1}, {"jins": "rast", "degree": 5}],
            "alt_upper": [{"jins": "nahawand", "degree": 5}], "tonic_default": "C", "microtonal": True,
        })
        profile = adapt_record(source).normalized_fields
        self.assertTrue(profile["octave_endpoint_present"])
        self.assertEqual(profile["scale_cents_source"][-1], 1200)
        self.assertEqual(profile["ajnas_source"][0]["degree"], 1)
        self.assertTrue(profile["degree_numbering_review_required"])

    def test_harmony_source_file_is_classified_as_harmony(self):
        source = self.record("harmony.yaml", "harmony", None, {"chords": {}, "progressions": {}})
        self.assertEqual(adapt_record(source).category, "harmony")

    def test_keyed_harmony_maps_expand_to_linked_children(self):
        source = self.record("harmony.yaml", "harmony", None, {
            "chords": {"maj": {"intervals": [0, 4, 7]}, "min": {"intervals": [0, 3, 7]}},
            "progressions": {"I_IV_V": {"degrees": [1, 4, 5]}},
        })
        adapted = adapt_records([source])
        self.assertEqual(len(adapted), 4)
        children = [item for item in adapted if item.parent_knowledge_id]
        self.assertEqual({item.source_collection for item in children}, {"harmony.chords", "harmony.progressions"})
        self.assertEqual({item.source_stable_id for item in children}, {"maj", "min", "I_IV_V"})
        self.assertTrue(all(item.category == "harmony" for item in children))
        self.assertEqual(len(group_by_category([source])["harmony"]), 4)

    def test_unreviewed_records_never_become_production_eligible(self):
        adapted = adapt_record(self.record("rhythms.x.yaml", "rhythms.x", "x", {"review_status": "todo"}))
        self.assertFalse(adapted.production_eligible)
        self.assertTrue(adapted.warnings)

    def test_reviewed_requires_traceable_license_provenance(self):
        payload = {"review_status": "approved", "provenance": [{"source_id": "book", "locator": "page:12", "license": "permission"}]}
        self.assertTrue(adapt_record(self.record("maqamat.yaml", "maqamat", "rast", payload)).production_eligible)
        payload["provenance"][0]["license"] = "unknown"
        self.assertFalse(adapt_record(self.record("maqamat.yaml", "maqamat", "rast", payload)).production_eligible)

    def test_payload_is_preserved_and_defensively_copied(self):
        payload = {"genre_id": "arab_pop", "nested": {"tempo": [90, 120]}, "custom_field": "keep"}
        adapted = adapt_record(self.record("genres/pop.yaml", "genres", "arab_pop", payload))
        adapted.source_payload["nested"]["tempo"].append(130)
        self.assertEqual(payload["nested"]["tempo"], [90, 120])
        self.assertEqual(adapted.source_payload["custom_field"], "keep")

    def test_missing_id_uses_stable_path_index_envelope_id(self):
        adapted = adapt_record(self.record("notes/manual.yaml", "manual", None, {"note": "keep"}, 3))
        self.assertIn("index-3", adapted.knowledge_id)
        self.assertEqual(adapted.category, "unknown")
        self.assertFalse(adapted.production_eligible)

    def test_grouping_keeps_unknown_records(self):
        records = [self.record("genres/a.yaml", "genres", "a", {"name": "A"}), self.record("misc/a.yaml", "misc", None, {"note": "B"})]
        grouped = group_by_category(records)
        self.assertEqual(len(grouped["genre"]), 1)
        self.assertEqual(len(grouped["unknown"]), 1)
        self.assertEqual(sum(map(len, grouped.values())), 2)
        self.assertEqual(len(adapt_records(records)), 2)

    def test_source_member_hash_is_retained_in_parent_and_nested_harmony(self):
        source = KnowledgeRecord(
            "maqam-daw/harmony.yaml",
            "harmony",
            0,
            None,
            {
                "chords": {"maj": {"intervals": [0, 400, 700]}},
                "progressions": {"I_V": {"degrees": [1, 5]}},
            },
            source_sha256="a" * 64,
        )
        adapted = adapt_records([source])
        self.assertEqual(len(adapted), 3)
        self.assertTrue(all(item.source_sha256 == "a" * 64 for item in adapted))

if __name__ == "__main__":
    unittest.main()
