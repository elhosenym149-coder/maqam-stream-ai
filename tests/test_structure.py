import unittest

from maqam_stream.knowledge_import import KnowledgeRecord
from maqam_stream.knowledge_index import KnowledgeIndex
from maqam_stream.structure import (
    arrangement_sections_from_structure,
    compile_genre_structure,
)


def approved_genre(form):
    return KnowledgeRecord(
        "styles/test.yaml", "styles", 0, "test.style",
        {
            "id": "test.style",
            "names": {"en": "Test Style", "ar": "اختبار"},
            "taxonomy": {"level": "style"},
            "review_status": "approved",
            "provenance": [{
                "source_id": "review-record",
                "locator": "fixture:1",
                "license": "permission",
            }],
            "tempo": {"bpm": {"min": 90, "max": 120}},
            "meter": ["4/4"],
            "form": form,
            "arrangement": {"density_curve": {"verse": 0.4}},
        },
    )


class StructureCompilerTests(unittest.TestCase):
    def test_compiles_explicit_section_order_and_bar_counts(self):
        index = KnowledgeIndex([approved_genre({
            "sections": ["intro", "verse", "chorus"],
            "typical_structure": ["intro", "verse", "chorus"],
            "bars": {"intro": 4, "verse": 8, "chorus": 8},
        })])
        plan = compile_genre_structure(index, "test.style", energy_override={"verse": 0.45})
        self.assertEqual(tuple(item.name for item in plan.sections), ("intro", "verse", "chorus"))
        self.assertEqual(tuple(item.bars for item in plan.sections), (4, 8, 8))
        self.assertEqual(plan.sections[1].energy, 0.45)
        self.assertEqual(plan.sections[1].duration_source, "source_form_bars")
        self.assertTrue(plan.knowledge_id.endswith("test.style"))

    def test_missing_bars_fail_instead_of_being_guessed(self):
        index = KnowledgeIndex([approved_genre({
            "sections": ["intro", "verse"],
            "bars": {"intro": 4},
        })])
        with self.assertRaisesRegex(ValueError, "explicit positive bar counts"):
            compile_genre_structure(index, "test.style")

    def test_explicit_user_bars_fill_only_missing_durations(self):
        index = KnowledgeIndex([approved_genre({
            "sections": ["intro", "verse"],
            "bars": {"intro": 4},
        })])
        plan = compile_genre_structure(
            index, "test.style", bars_override={"verse": 12}
        )
        self.assertEqual(tuple(item.bars for item in plan.sections), (4, 12))
        self.assertEqual(plan.sections[1].duration_source, "explicit_user_override")

    def test_unreviewed_genre_is_blocked(self):
        record = approved_genre({"sections": ["verse"], "bars": {"verse": 8}})
        payload = dict(record.payload)
        payload.pop("review_status")
        index = KnowledgeIndex([KnowledgeRecord(
            record.source_path, record.collection, record.index, record.stable_id, payload
        )])
        with self.assertRaisesRegex(ValueError, "not production eligible"):
            compile_genre_structure(index, "test.style")

    def test_section_reordering_must_be_exact_permutation(self):
        index = KnowledgeIndex([approved_genre({
            "sections": ["verse", "chorus"],
            "bars": {"verse": 8, "chorus": 8},
        })])
        with self.assertRaisesRegex(ValueError, "exact permutation"):
            compile_genre_structure(index, "test.style", section_order=("verse", "outro"))

    def test_structure_bridge_requires_explicit_role_material_and_preserves_order(self):
        index = KnowledgeIndex([approved_genre({
            "sections": ["intro", "verse"],
            "bars": {"intro": 4, "verse": 8},
        })])
        structure = compile_genre_structure(
            index, "test.style", energy_override={"intro": 0.2, "verse": 0.6}
        )
        bindings = {
            "intro": {
                "harmony_progression_id": "intro-harmony",
                "harmony_root_midi": 48,
                "bass_progression_id": "intro-bass",
                "melody": {"events": [{"degree": 0}]},
            },
            "verse": {
                "energy": 0.8,
                "harmony_progression_id": "verse-harmony",
                "harmony_root_midi": 53,
                "bass_progression_id": "verse-bass",
                "melody": {"events": [{"degree": 2}]},
            },
        }
        sections = arrangement_sections_from_structure(structure, bindings)
        self.assertEqual([item["name"] for item in sections], ["intro", "verse"])
        self.assertEqual([item["bars"] for item in sections], [4, 8])
        self.assertEqual([item["energy"] for item in sections], [0.2, 0.8])

    def test_structure_bridge_rejects_missing_or_extra_section_bindings(self):
        index = KnowledgeIndex([approved_genre({
            "sections": ["verse"], "bars": {"verse": 8},
        })])
        structure = compile_genre_structure(index, "test.style")
        with self.assertRaisesRegex(ValueError, "exactly cover"):
            arrangement_sections_from_structure(structure, {})

    def test_structure_bridge_rejects_missing_energy_and_musical_material(self):
        index = KnowledgeIndex([approved_genre({
            "sections": ["verse"], "bars": {"verse": 8},
        })])
        structure = compile_genre_structure(index, "test.style")
        with self.assertRaisesRegex(ValueError, "explicit energy"):
            arrangement_sections_from_structure(structure, {
                "verse": {
                    "harmony_progression_id": "h",
                    "harmony_root_midi": 48,
                    "bass_progression_id": "b",
                    "melody": {"events": [{"degree": 0}]},
                }
            })

    def test_density_curve_is_not_silently_executed(self):
        index = KnowledgeIndex([approved_genre({
            "sections": ["verse"], "bars": {"verse": 8},
        })])
        plan = compile_genre_structure(index, "test.style")
        self.assertIsNone(plan.sections[0].energy)
        self.assertIn("not executed", plan.diagnostics[0])


if __name__ == "__main__":
    unittest.main()
