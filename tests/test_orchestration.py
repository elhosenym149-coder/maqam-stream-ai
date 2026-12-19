import unittest

from maqam_stream.orchestration import (
    ClockProposal,
    ConstraintSet,
    SongBrief,
    SourceChoice,
    SourceMap,
    resolve_master_clock,
    resolve_source_cell,
    validate_master_clock_values,
    validate_source_map_for_brief,
    song_brief_from_dict,
    song_brief_to_dict,
    source_map_from_dict,
    source_map_to_dict,
    resolve_source_map_knowledge,
    SongState,
    MasterClock,
    ClockFieldDecision,
    SectionMeterProposal,
    resolve_section_meters,
    attach_section_meters,
    user_clock_locks_from_brief,
    build_source_map_from_brief_styles,
    resolve_brief_master_clock,
)


class OrchestrationContractTests(unittest.TestCase):
    def brief(self):
        return SongBrief(
            title="Test song",
            styles=("arab_pop",),
            roles=("drums", "bass"),
            sections=("verse", "chorus"),
            seed=42,
            knowledge_version="fixture-v1",
        )

    def test_song_brief_is_versioned_and_rejects_duplicate_roles(self):
        self.assertEqual(self.brief().schema_version, "1.0")
        with self.assertRaisesRegex(ValueError, "unique"):
            SongBrief("x", (), ("bass", "bass"), ("verse",), 1, "v1")

    def test_hard_and_soft_constraints_cannot_overlap(self):
        with self.assertRaisesRegex(ValueError, "both hard and soft"):
            ConstraintSet(hard={"tempo": 120}, soft={"tempo": 110})

    def test_role_default_is_used_and_weights_normalized_separately(self):
        source_map = SourceMap(defaults={
            "drums": (
                SourceChoice("maqsoum", influence_strength=0.9, mixture_weight=3.0),
                SourceChoice("breakbeat", influence_strength=0.4, mixture_weight=1.0),
            )
        })
        cell = resolve_source_cell(source_map, "verse", "drums")
        self.assertEqual(cell.origin, "role_default")
        self.assertAlmostEqual(cell.sources[0].mixture_weight, 0.75)
        self.assertAlmostEqual(cell.sources[1].mixture_weight, 0.25)
        self.assertEqual(cell.sources[0].influence_strength, 0.9)

    def test_section_role_override_replaces_default(self):
        source_map = SourceMap(
            defaults={"bass": (SourceChoice("arab_pop"),)},
            overrides={
                ("chorus", "bass"): (
                    SourceChoice("funk", mixture_weight=2),
                    SourceChoice("rock", mixture_weight=2),
                )
            },
        )
        cell = resolve_source_cell(source_map, "chorus", "bass")
        self.assertEqual(cell.origin, "section_role_override")
        self.assertEqual(tuple(x.style_id for x in cell.sources), ("funk", "rock"))
        self.assertEqual(tuple(x.mixture_weight for x in cell.sources), (0.5, 0.5))

    def test_unreviewed_sources_remain_marked_and_are_not_promoted(self):
        source_map = SourceMap(defaults={"melody": (SourceChoice("maqam_card"),)})
        cell = resolve_source_cell(source_map, "verse", "melody")
        self.assertEqual(cell.sources[0].review_status, "research_only")

    def test_clock_uses_field_specific_precedence_and_reports_conflicts(self):
        proposals = (
            ClockProposal("brief", {"tempo_bpm": 120, "meter": (4, 4)}),
            ClockProposal("genre", {"tempo_bpm": 110, "meter": (6, 8)}),
            ClockProposal("section", {"meter": (7, 8)}),
        )
        clock = resolve_master_clock(
            proposals,
            {
                "tempo_bpm": ("brief", "genre"),
                "meter": ("section", "brief", "genre"),
            },
        )
        self.assertEqual(clock.value("tempo_bpm"), 120)
        self.assertEqual(clock.value("meter"), (7, 8))
        self.assertEqual(clock.decisions["tempo_bpm"].owner, "brief")
        self.assertEqual(clock.decisions["meter"].owner, "section")
        self.assertEqual(len(clock.diagnostics), 2)

    def test_user_lock_wins_over_every_proposal(self):
        proposals = (ClockProposal("genre", {"swing": 0.62}),)
        clock = resolve_master_clock(proposals, {"swing": ("genre",)}, locked={"swing": 0.5})
        self.assertEqual(clock.value("swing"), 0.5)
        self.assertEqual(clock.decisions["swing"].owner, "user_lock")

    def test_hard_clock_proposal_overrides_soft_precedence(self):
        proposals = (
            ClockProposal("brief", {"tempo_bpm": 120}),
            ClockProposal("section", {"tempo_bpm": 90}, hard=True),
        )
        clock = resolve_master_clock(
            proposals, {"tempo_bpm": ("brief", "section")}
        )
        self.assertEqual(clock.value("tempo_bpm"), 90)
        self.assertEqual(clock.decisions["tempo_bpm"].owner, "section")

    def test_conflicting_hard_clock_proposals_fail_closed(self):
        proposals = (
            ClockProposal("section_a", {"meter": (4, 4)}, hard=True),
            ClockProposal("section_b", {"meter": (7, 8)}, hard=True),
        )
        with self.assertRaisesRegex(ValueError, "conflicting hard proposals"):
            resolve_master_clock(
                proposals, {"meter": ("section_a", "section_b")}
            )

    def test_missing_precedence_is_not_guessed(self):
        proposals = (ClockProposal("genre", {"tempo_bpm": 120}),)
        with self.assertRaisesRegex(ValueError, "precedence is required"):
            resolve_master_clock(proposals, {})

    def test_source_map_must_cover_every_brief_section_role_cell(self):
        brief = self.brief()
        source_map = SourceMap(defaults={"drums": (SourceChoice("maqsoum"),)})
        with self.assertRaisesRegex(ValueError, "no source-map entry"):
            validate_source_map_for_brief(source_map, brief)

    def test_source_map_full_coverage_resolves_deterministically(self):
        brief = self.brief()
        source_map = SourceMap(defaults={
            "drums": (SourceChoice("maqsoum"),),
            "bass": (SourceChoice("arab_pop_bass"),),
        })
        cells = validate_source_map_for_brief(source_map, brief)
        self.assertEqual(len(cells), 4)
        self.assertEqual(
            tuple((x.section, x.role) for x in cells),
            (
                ("verse", "drums"),
                ("verse", "bass"),
                ("chorus", "drums"),
                ("chorus", "bass"),
            ),
        )

    def test_clock_values_have_transport_validation(self):
        valid = resolve_master_clock(
            (
                ClockProposal(
                    "brief",
                    {"tempo_bpm": 120, "meter": (4, 4), "swing": 0.5},
                ),
            ),
            {
                "tempo_bpm": ("brief",),
                "meter": ("brief",),
                "swing": ("brief",),
            },
        )
        validate_master_clock_values(valid)
        invalid = resolve_master_clock(
            (ClockProposal("brief", {"tempo_bpm": 0}),),
            {"tempo_bpm": ("brief",)},
        )
        with self.assertRaisesRegex(ValueError, "tempo_bpm"):
            validate_master_clock_values(invalid)

    def test_song_brief_json_round_trip(self):
        brief = self.brief()
        self.assertEqual(song_brief_from_dict(song_brief_to_dict(brief)), brief)

    def test_source_map_json_round_trip_is_stable(self):
        source_map = SourceMap(
            defaults={"bass": (SourceChoice("arab_pop", influence_strength=0.7),)},
            overrides={
                ("chorus", "bass"): (
                    SourceChoice("funk", mixture_weight=2.0),
                    SourceChoice("rock", mixture_weight=1.0),
                )
            },
        )
        encoded = source_map_to_dict(source_map)
        decoded = source_map_from_dict(encoded)
        self.assertEqual(source_map_to_dict(decoded), encoded)
        self.assertEqual(
            resolve_source_cell(decoded, "chorus", "bass"),
            resolve_source_cell(source_map, "chorus", "bass"),
        )

    def test_source_map_parser_rejects_duplicate_override_cells(self):
        payload = {
            "defaults": {"bass": [{"style_id": "base"}]},
            "overrides": [
                {"section": "chorus", "role": "bass", "sources": [{"style_id": "a"}]},
                {"section": "chorus", "role": "bass", "sources": [{"style_id": "b"}]},
            ],
        }
        with self.assertRaisesRegex(ValueError, "duplicate SourceMap override"):
            source_map_from_dict(payload)

    def test_precedence_cannot_reference_unknown_source(self):
        proposals = (ClockProposal("brief", {"tempo_bpm": 120}),)
        with self.assertRaisesRegex(ValueError, "unknown sources"):
            resolve_master_clock(proposals, {"tempo_bpm": ("missing", "brief")})


    def test_nested_contract_mappings_are_deeply_immutable(self):
        brief = SongBrief(
            "Immutable", (), ("melody",), ("verse",), 1, "v1",
            constraints=ConstraintSet(hard={"tempo": {"min": 100}}),
        )
        with self.assertRaises(TypeError):
            brief.constraints.hard["tempo"]["min"] = 120
        source_map = SourceMap(defaults={"melody": (SourceChoice("style"),)})
        with self.assertRaises(TypeError):
            source_map.defaults["melody"] = ()
        proposal = ClockProposal("brief", {"tempo_bpm": 120})
        with self.assertRaises(TypeError):
            proposal.values["tempo_bpm"] = 90

    def test_song_brief_seed_rejects_bool_and_float(self):
        base = song_brief_to_dict(self.brief())
        for value in (True, 42.0, "42"):
            payload = dict(base, seed=value)
            with self.assertRaisesRegex(ValueError, "integer"):
                song_brief_from_dict(payload)

    def test_clock_proposal_hard_must_be_boolean(self):
        with self.assertRaisesRegex(ValueError, "boolean"):
            ClockProposal("brief", {"tempo_bpm": 120}, hard=1)

    def test_source_map_binding_fails_closed_for_research_records(self):
        from maqam_stream.knowledge_import import KnowledgeRecord
        from maqam_stream.knowledge_index import KnowledgeIndex
        brief = SongBrief("Song", ("pop",), ("melody",), ("verse",), 1, "v1")
        source_map = SourceMap(defaults={"melody": (SourceChoice("pop"),)})
        record = KnowledgeRecord(
            "styles/pop.yaml", "styles", 0, "pop",
            {"id": "pop", "names": {"en": "Pop"}, "taxonomy": {}},
        )
        index = KnowledgeIndex([record])
        with self.assertRaisesRegex(ValueError, "blocked"):
            resolve_source_map_knowledge(source_map, brief, index)

    def test_source_map_research_binding_is_traceable_but_not_production(self):
        from maqam_stream.knowledge_import import KnowledgeRecord
        from maqam_stream.knowledge_index import KnowledgeIndex
        brief = SongBrief("Song", ("pop",), ("melody",), ("verse",), 1, "v1")
        source_map = SourceMap(defaults={"melody": (SourceChoice("pop", review_status="approved"),)})
        record = KnowledgeRecord(
            "styles/pop.yaml", "styles", 0, "pop",
            {"id": "pop", "names": {"en": "Pop"}, "taxonomy": {}},
        )
        result = resolve_source_map_knowledge(source_map, brief, KnowledgeIndex([record]), require_production=False)
        self.assertEqual(len(result.bindings), 1)
        self.assertFalse(result.bindings[0].production_eligible)
        self.assertEqual(result.bindings[0].review_status, "unreviewed")
        self.assertEqual(result.diagnostics[0].code, "SOURCE_RESEARCH_ONLY")

    def test_section_meter_resolver_uses_source_precedence_per_section(self):
        result = resolve_section_meters(
            ("verse", "chorus"),
            (
                SectionMeterProposal("verse", "bass", (6, 8)),
                SectionMeterProposal("verse", "drums", (4, 4)),
                SectionMeterProposal("chorus", "bass", (7, 8)),
                SectionMeterProposal("chorus", "drums", (4, 4)),
            ),
            ("drums", "bass"),
        )
        self.assertEqual(result.decisions["verse"].meter, (4, 4))
        self.assertEqual(result.decisions["chorus"].meter, (4, 4))
        self.assertEqual(result.decisions["verse"].owner, "drums")
        self.assertEqual(len(result.diagnostics), 2)

    def test_section_meter_hard_proposal_beats_soft_precedence(self):
        result = resolve_section_meters(
            ("verse",),
            (
                SectionMeterProposal("verse", "drums", (4, 4), hard=False),
                SectionMeterProposal("verse", "tonal_planner", (7, 8), hard=True),
            ),
            ("drums", "bass"),
        )
        self.assertEqual(result.decisions["verse"].meter, (7, 8))
        self.assertEqual(result.decisions["verse"].owner, "tonal_planner")

    def test_conflicting_hard_section_meters_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "conflicting hard meter"):
            resolve_section_meters(
                ("verse",),
                (
                    SectionMeterProposal("verse", "drums", (4, 4), hard=True),
                    SectionMeterProposal("verse", "bass", (6, 8), hard=True),
                ),
                ("drums", "bass"),
            )

    def test_user_locked_section_meter_overrides_source_conflicts(self):
        result = resolve_section_meters(
            ("chorus",),
            (
                SectionMeterProposal("chorus", "drums", (4, 4), hard=True),
                SectionMeterProposal("chorus", "bass", (6, 8), hard=True),
            ),
            ("drums", "bass"),
            user_locks={"chorus": (7, 8)},
        )
        self.assertEqual(result.decisions["chorus"].meter, (7, 8))
        self.assertTrue(result.decisions["chorus"].locked)
        self.assertEqual(result.decisions["chorus"].owner, "user_lock")
        self.assertIn("SECTION_METER_LOCK_OVERRIDE", [item.code for item in result.diagnostics])

    def test_section_meter_resolution_requires_each_section_to_have_a_source(self):
        with self.assertRaisesRegex(ValueError, "no meter proposal"):
            resolve_section_meters(("verse",), (), ("drums", "bass"))

    def test_section_meter_clock_attachment_exposes_meter_for_section(self):
        clock = MasterClock({
            "meter": ClockFieldDecision("meter", (4, 4), "default", ("default",), False)
        })
        resolved = resolve_section_meters(
            ("verse", "chorus"),
            (
                SectionMeterProposal("verse", "drums", (4, 4)),
                SectionMeterProposal("chorus", "drums", (7, 8)),
            ),
            ("drums",),
        )
        combined = attach_section_meters(clock, resolved)
        self.assertEqual(combined.meter_for("verse"), (4, 4))
        self.assertEqual(combined.meter_for("chorus"), (7, 8))
        self.assertEqual(combined.meter_for("bridge"), (4, 4))

    def test_source_map_binding_checks_exact_knowledge_record_id(self):
        from maqam_stream.knowledge_import import KnowledgeRecord
        from maqam_stream.knowledge_index import KnowledgeIndex
        brief = SongBrief("Song", ("pop",), ("melody",), ("verse",), 1, "v1")
        source_map = SourceMap(defaults={"melody": (
            SourceChoice("pop", source_record_id="wrong-envelope"),
        )})
        record = KnowledgeRecord(
            "styles/pop.yaml", "styles", 0, "pop",
            {"id": "pop", "names": {"en": "Pop"}, "taxonomy": {}},
        )
        with self.assertRaisesRegex(ValueError, "source_record_id mismatch"):
            resolve_source_map_knowledge(
                source_map, brief, KnowledgeIndex([record]), require_production=False
            )


    def test_stage_and_song_state_snapshots_freeze_nested_payloads(self):
        from maqam_stream.orchestration import StageResult
        brief = SongBrief("Freeze", (), ("drums",), ("verse",), 1, "v1")
        source_map = SourceMap(defaults={"drums": (SourceChoice("style"),)})
        stage = StageResult(
            "rhythm", "in", "out",
            {"events": [{"step": 1, "velocity": 90}]},
        )
        state = SongState("out", brief, source_map, stage_results=[stage])
        self.assertIsInstance(state.stage_results, tuple)
        with self.assertRaises(TypeError):
            stage.payload["events"][0]["step"] = 2
        with self.assertRaises(AttributeError):
            state.stage_results.append(stage)

    def test_song_state_rejects_invalid_stage_or_clock_types(self):
        brief = SongBrief("Bad", (), ("drums",), ("verse",), 1, "v1")
        source_map = SourceMap(defaults={"drums": (SourceChoice("style"),)})
        with self.assertRaisesRegex(ValueError, "StageResult"):
            SongState("bad", brief, source_map, stage_results=("not-a-stage",))
        with self.assertRaisesRegex(ValueError, "MasterClock"):
            SongState("bad", brief, source_map, master_clock={})

    def test_source_map_builder_uses_explicit_brief_style_weights(self):
        brief = SongBrief(
            "Weighted", ("pop", "afro"), ("drums", "bass"), ("verse",), 1, "v1",
            style_weights={"pop": 0.7, "afro": 0.3},
        )
        source_map = build_source_map_from_brief_styles(
            brief,
            take_by_role={"drums": "rhythm_refs"},
            influence_strength_by_style={"pop": 0.8},
        )
        drums = resolve_source_cell(source_map, "verse", "drums")
        weights = {item.style_id: item.mixture_weight for item in drums.sources}
        self.assertAlmostEqual(weights["pop"], 0.7)
        self.assertAlmostEqual(weights["afro"], 0.3)
        self.assertEqual(drums.sources[0].take, "rhythm_refs")
        self.assertEqual(drums.sources[0].influence_strength, 0.8)
        self.assertTrue(all(item.review_status == "research_only" for item in drums.sources))

    def test_source_map_builder_rejects_unknown_role_and_style_overrides(self):
        brief = SongBrief("Bad", ("pop",), ("drums",), ("verse",), 1, "v1")
        with self.assertRaisesRegex(ValueError, "roles absent"):
            build_source_map_from_brief_styles(brief, take_by_role={"bass": "all"})
        with self.assertRaisesRegex(ValueError, "styles absent"):
            build_source_map_from_brief_styles(brief, influence_strength_by_style={"jazz": 0.5})

    def test_brief_master_clock_combines_exact_user_locks_and_section_meters(self):
        brief = SongBrief(
            "Clock", ("pop",), ("drums",), ("verse", "chorus"), 1, "v1",
            tempo_preference=100, tonic="D",
        )
        clock = resolve_brief_master_clock(
            brief,
            (
                ClockProposal("drums", {"tempo_bpm": 120, "meter": (4, 4)}, hard=True),
                ClockProposal("bass", {"tempo_bpm": 110}, hard=False),
            ),
            {"tempo_bpm": ("drums", "bass"), "meter": ("drums", "bass"), "tonic": ("drums", "bass")},
            section_meter_proposals=(
                SectionMeterProposal("drums", "verse", (4, 4), hard=True),
                SectionMeterProposal("bass", "verse", (6, 8), hard=False),
            ),
            section_precedence=("drums", "bass"),
            user_section_meter_locks={"chorus": (3, 4)},
        )
        self.assertEqual(clock.value("tempo_bpm"), 100.0)
        self.assertEqual(clock.value("tonic"), "D")
        self.assertEqual(clock.meter_for("verse"), (4, 4))
        self.assertEqual(clock.meter_for("chorus"), (3, 4))

    def test_brief_tempo_range_does_not_become_an_arbitrary_lock(self):
        brief = SongBrief(
            "Clock", ("pop",), ("drums",), ("verse",), 1, "v1",
            tempo_preference=(90, 110),
        )
        clock = resolve_brief_master_clock(
            brief,
            (ClockProposal("drums", {"tempo_bpm": 104}, hard=True),),
            {"tempo_bpm": ("drums",)},
        )
        self.assertEqual(clock.value("tempo_bpm"), 104)

    def test_user_clock_locks_extract_only_exact_values(self):
        exact = SongBrief(
            "Exact", ("pop",), ("drums",), ("verse",), 1, "v1",
            tempo_preference=100, tonic="D",
        )
        ranged = SongBrief(
            "Range", ("pop",), ("drums",), ("verse",), 1, "v1",
            tempo_preference=(90, 110), tonic="D",
        )
        self.assertEqual(user_clock_locks_from_brief(exact), {"tempo_bpm": 100.0, "tonic": "D"})
        self.assertEqual(user_clock_locks_from_brief(ranged), {"tonic": "D"})

    def test_empty_clock_proposal_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "non-empty"):
            ClockProposal("empty", {})

    def test_extended_song_brief_fields_round_trip(self):
        brief = SongBrief(
            "Extended",
            ("pop", "afro"),
            ("drums", "melody"),
            ("verse", "chorus"),
            77,
            "knowledge-v2",
            style_weights={"pop": 0.65, "afro": 0.35},
            mood=("warm", "uplifting"),
            tempo_preference=(92, 108),
            tonic="D",
            maqam="rast",
            vocal={"enabled": True, "register": "alto"},
            lyrics={"language": "ar", "theme": "hope"},
            references=("ref:demo-1",),
            arrangement_strictness=0.8,
        )
        restored = song_brief_from_dict(song_brief_to_dict(brief))
        self.assertEqual(restored, brief)
        self.assertEqual(restored.style_weights["pop"], 0.65)
        self.assertEqual(restored.tempo_preference, (92.0, 108.0))
        self.assertEqual(restored.maqam, "rast")

    def test_song_brief_rejects_invalid_style_weights_and_tempo(self):
        with self.assertRaisesRegex(ValueError, "positive total"):
            SongBrief(
                "Bad", ("pop",), ("drums",), ("verse",), 1, "v1",
                style_weights={"pop": 0.0},
            )
        with self.assertRaisesRegex(ValueError, "tempo_preference"):
            SongBrief(
                "Bad", ("pop",), ("drums",), ("verse",), 1, "v1",
                tempo_preference=500,
            )


if __name__ == "__main__":
    unittest.main()
