import unittest

from maqam_stream.orchestration import (
    SongBrief,
    SourceChoice,
    SourceMap,
    resolve_source_cell,
)
from maqam_stream.remix import (
    morph_role_sources,
    replace_structure_sections,
    resize_structure_bars,
    shift_source_weight,
    swap_roles,
    transfer_role_style,
)
from maqam_stream.structure import GenreStructurePlan, StructureSection


class RemixOperationsTests(unittest.TestCase):
    def setUp(self):
        self.brief = SongBrief(
            "Remix", ("a", "b"), ("drums", "bass"), ("intro", "verse", "chorus"), 11, "v1"
        )
        self.source_map = SourceMap(defaults={
            "drums": (
                SourceChoice("trap", influence_strength=0.9, mixture_weight=0.8),
                SourceChoice("afro", influence_strength=0.5, mixture_weight=0.2),
            ),
            "bass": (SourceChoice("arabic_pop"),),
        })

    def test_swap_roles_swaps_effective_cells_and_defaults(self):
        swapped = swap_roles(self.source_map, self.brief, "drums", "bass")
        self.assertEqual(
            {x.style_id for x in resolve_source_cell(swapped, "verse", "drums").sources},
            {"arabic_pop"},
        )
        self.assertEqual(
            {x.style_id for x in resolve_source_cell(swapped, "verse", "bass").sources},
            {"trap", "afro"},
        )

    def test_shift_weight_changes_mixture_not_influence(self):
        changed = shift_source_weight(
            self.source_map, self.brief, "verse", "drums", "trap", 3.0
        )
        cell = resolve_source_cell(changed, "verse", "drums")
        by_id = {x.style_id: x for x in cell.sources}
        self.assertAlmostEqual(by_id["trap"].mixture_weight, 3 / 3.2)
        self.assertAlmostEqual(by_id["afro"].mixture_weight, 0.2 / 3.2)
        self.assertEqual(by_id["trap"].influence_strength, 0.9)

    def test_shift_weight_rejects_unknown_source_and_zero_total(self):
        with self.assertRaisesRegex(ValueError, "not selected"):
            shift_source_weight(self.source_map, self.brief, "verse", "drums", "jazz", 1.0)
        zeroed = shift_source_weight(
            self.source_map, self.brief, "verse", "drums", "trap", 0.0
        )
        with self.assertRaisesRegex(ValueError, "more than zero"):
            shift_source_weight(zeroed, self.brief, "verse", "drums", "afro", 0.0)

    def test_transfer_style_replaces_one_cell_only(self):
        changed = transfer_role_style(
            self.source_map, self.brief, "chorus", "drums", "jazz.fusion"
        )
        self.assertEqual(
            [x.style_id for x in resolve_source_cell(changed, "chorus", "drums").sources],
            ["jazz.fusion"],
        )
        self.assertEqual(
            {x.style_id for x in resolve_source_cell(changed, "verse", "drums").sources},
            {"trap", "afro"},
        )

    def test_morph_interpolates_weights_across_sections(self):
        changed = morph_role_sources(
            self.source_map, self.brief, "drums", "trap", "house"
        )
        expected = {"intro": (1.0, 0.0), "verse": (0.5, 0.5), "chorus": (0.0, 1.0)}
        for section, weights in expected.items():
            cell = resolve_source_cell(changed, section, "drums")
            by_id = {x.style_id: x.mixture_weight for x in cell.sources}
            self.assertAlmostEqual(by_id["trap"], weights[0])
            self.assertAlmostEqual(by_id["house"], weights[1])

    def test_morph_requires_distinct_styles(self):
        with self.assertRaisesRegex(ValueError, "two distinct"):
            morph_role_sources(self.source_map, self.brief, "drums", "trap", "trap")

    def test_resize_bars_records_explicit_user_override(self):
        plan = GenreStructurePlan(
            "genre", "knowledge:genre", (
                StructureSection("verse", 8, 0.5, "source_form_bars"),
                StructureSection("chorus", 8, 0.8, "source_form_bars"),
            ), 90, 120, ((4, 4),), (),
        )
        resized = resize_structure_bars(plan, {"chorus": 16})
        self.assertEqual(resized.sections[1].bars, 16)
        self.assertEqual(resized.sections[1].duration_source, "explicit_user_override")
        self.assertEqual(resized.sections[0].bars, 8)

    def test_replace_sections_supports_explicit_extend_cut_and_reorder(self):
        plan = GenreStructurePlan(
            "genre", "knowledge:genre", (
                StructureSection("verse", 8, 0.5, "source_form_bars"),
                StructureSection("chorus", 8, 0.8, "source_form_bars"),
            ), 90, 120, ((4, 4),), (),
        )
        changed = replace_structure_sections(plan, (
            StructureSection("intro", 4, 0.2, "explicit_user_override"),
            StructureSection("chorus", 12, 0.9, "explicit_user_override"),
        ))
        self.assertEqual([x.name for x in changed.sections], ["intro", "chorus"])
        self.assertEqual([x.bars for x in changed.sections], [4, 12])

    def test_replace_sections_rejects_duplicate_names(self):
        plan = GenreStructurePlan(
            "genre", "knowledge:genre", (StructureSection("verse", 8, 0.5, "source"),),
            90, 120, (), (),
        )
        with self.assertRaisesRegex(ValueError, "unique"):
            replace_structure_sections(plan, (
                StructureSection("verse", 8, 0.5, "source"),
                StructureSection("verse", 4, 0.2, "source"),
            ))


if __name__ == "__main__":
    unittest.main()
