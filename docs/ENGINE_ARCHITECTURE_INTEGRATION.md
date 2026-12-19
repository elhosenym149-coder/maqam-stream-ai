# Engine Architecture Integration Review

**Source:** user-supplied `engine-architecture.yaml`, version `0.2`, marked `design_only`.
**Archive:** The newly supplied ZIP contains `maqam-daw/engine-architecture.yaml`; the separately uploaded YAML is byte-for-byte equal to that embedded copy. The branch's existing `knowledge/source/maqam-daw-knowledge.zip` is an older, different binary snapshot; the new ZIP still needs a separate versioned repository addition and content diff.
**Review date:** 19 December 2026.
**Status:** accepted as the target architecture direction for planning; not a claim that every described capability is implemented.

## Why this architecture matters

The source describes a data-driven composition system rather than a single prompt-to-MIDI generator. Its central idea is a per-section, per-role source map: drums, bass, harmony, pad, melody, vocal, FX and production can draw from different style cards with explicit strengths and optional secondary sources. A shared song clock and explicit conflict resolution keep those roles musically compatible.

It also describes an independently replaceable pipeline: intent parsing, blend resolution, structure, tonality, harmony, rhythm, melody, arranging, instrument performance, humanization, production and rendering. Cross-cutting requirements include deterministic seeds, versioned knowledge, explainability, hard/soft constraints, evaluation against golden songs, and user-controlled locks/remix operations.

## Architecture-to-repository mapping

| Source architecture concept | Existing repository foundation | Gap / next implementation |
|---|---|---|
| SongBrief and intent parser | Brief/generation contracts and CLI/API foundations | Canonical versioned SongBrief, Arabic/English aliases, mood modifiers, role vocabulary, candidate briefs and explicit ambiguity report |
| Per-role/per-section blend resolver | Genre profiles, weighted reference resolver, knowledge index | Canonical source-map schema, field ownership, weighted merge semantics, conflict registry, role/section overrides |
| Structure planner | Genre form and density data preserved in staging | Typed section plan, exact duration/bar semantics, free-time sections, transitions and suite/wasla sequence |
| Tonal planner | Maqam source profiles, cents validation, tuning/Sayr fields in arrangement plan | Regional intonation, jins/degree grammar, tonic policy, Sayr transitions, ghammāz and cadence knowledge |
| Harmony generator | Explicit chord/progression schemas and compiler | Audited chord vocabulary, progression grammar, modal/drone/vamp modes, substitutions and voicing rules |
| Rhythm generator | 157 rhythm profiles and guarded rhythm execution contract | Source notation key, lane-specific event grammar, fills, tala/iqa definitions and polyrhythm rules |
| Melody generator | Starter melody and explicit arrangement-plan melody events | Reviewed melodic grammar, ornaments, phrase/cadence rules, register and Arabic/other-language prosody |
| Arranger | 206 genre cards and four-track render-plan compiler | Executable typed arrangement rules, per-role instrument choices, conditionals, density curves and transitions |
| Performance engine | MIDI event and pitch-bend foundations | Instrument ontology, physical playability, techniques, keyswitch/CC/MPE and sample-library mapping |
| Humanizer | Deterministic event/timing foundation | Style-aware timing/velocity distributions, rubato and reproducible humanization |
| Production engine | No full production renderer yet | MixPlan schema, effect-chain vocabulary, mix templates, loudness targets and optional DAW integration |
| Renderer | Type 1 MIDI render-plan CLI/API | Project interchange, stems/audio rendering and export adapters |
| Remix/state model | Deterministic seed and explicit plan contracts | Immutable SongState, version tree, scoped reroll, swap/transfer/morph, lock/unlock, undo/redo |
| Evaluation/explainability | Tests, provenance and review gates | Explain report per decision, golden-song suite, listening rubric and feedback loop |

## Design decisions for integration

1. Treat this YAML as an architecture specification, not executable knowledge. Do not load its illustrative examples as production records.
2. Keep the current deterministic `render-plan` path as a stable lower-level compiler. New orchestration should produce validated plans for it; do not silently replace the legacy `generate` path.
3. Introduce canonical, versioned contracts before implementing each pipeline stage. Every stage should accept explicit input state and seed, return a new state plus diagnostics, and avoid hidden mutation.
4. Keep source selection at the `section × role` cell level. A global genre blend is only a default from which explicit role/section overrides are derived.
5. Separate hard constraints from soft preferences. Hard constraints must never be relaxed by a slider; soft preferences may be traded off and explained.
6. Keep a single shared timing/tonal authority per song or section, but define separate precedence rules for tempo, meter, tonic, tuning and swing. Do not use one generic priority list for all fields.
7. Store weights with explicit semantics. Distinguish source influence strength from normalized mixture weights; validate each independently.
8. Keep model/AI output advisory. It may propose candidate briefs, source maps or events, but deterministic validators and user locks remain authoritative.
9. Keep musical source records research-only until their semantics, provenance, licensing and expert review gates pass.
10. Keep audio production, sample-library loading and external DAW automation as separate adapters; they are not implied by MIDI plan compilation.

## Source ambiguities and contradictions to resolve

- The `strictness` comments in `song_brief.arrangement_criterion` and `arrangement_criterion.strictness_effect` describe different effects at the high end. One says strictness 1.0 means only hard constraints govern; the other says 1.0 applies both hard and soft constraints. These must be reconciled before implementation.
- The example uses a role `strength: 0.9` alongside `mix_with.weight: 0.3`, while the probability section says weights are normalized to 1.0. Influence strength and mixture share therefore need separate fields or a formal normalization rule.
- The source uses two shapes for `source_map`: simple style IDs under `SongBrief`, and richer entries with `take`, `strength` and `mix_with` under `arrangement_criterion`. Define one canonical shape and a migration adapter.
- The shared clock lists tonic and scale as song-level values, while per-role sources may request different tonal material. Define whether role sources transpose, adapt to the chosen maqam, or produce a visible conflict.
- The clock's source priority is presented as one list although tempo, meter, tonic, tuning and swing can have different owners. Define field-specific precedence and per-section meter handling.
- Free-time sections, polymeter, tuplets and grid conversion need exact timing contracts; a textual description is not enough to generate MIDI safely.
- The `identity_core`, `flexible`, `conflicts`, `taxonomy.influences`, and `conditionals` structures are referenced but not fully specified in this file.
- The example `MVP` slices and phase status are historical design notes. They do not supersede the repository's current tested implementation or completion ledger.
- The original source says `status: design_only`; this remains the status of that source document. It is not a statement that the repository's existing compiler work is design-only.

## Recommended implementation order

1. Freeze the canonical SongBrief, SourceMap, SongState, StageResult, diagnostics and constraint contracts.
2. Implement a deterministic source-map/blend resolver and field-specific master-clock resolver, with explicit conflict reports.
3. Build the structure planner from reviewed genre form/density data.
4. Complete source semantics for chords/progressions, rhythm and maqam before enabling those records in production.
5. Implement stage generators against typed reviewed knowledge and the existing render-plan compiler.
6. Add locks, scoped rerolls, version history and explainability.
7. Add instrument performance and humanization, then production and non-MIDI render adapters.
8. Establish golden songs and target-DAW listening acceptance before claiming musical completion.

## Acceptance gates

- Same brief + knowledge version + seed yields the same plan.
- Every selected source is traceable to a knowledge record and its review/license state.
- Every role/section source choice and weight is visible in the explain report.
- Hard constraints are never overridden by soft preferences or AI suggestions.
- Locked stages/roles/sections remain byte-for-byte stable during scoped rerolls.
- Unknown conflicts are surfaced, not silently repaired.
- Invalid, ambiguous, unreviewed or unlicensed knowledge cannot enter production.
- Generated events pass structural and musical rule checks; DAW audition is separately recorded.


## First executable orchestration foundation — implemented

Added `src/maqam_stream/orchestration.py` and `tests/test_orchestration.py`.

Implemented contracts:
- Versioned immutable `SongBrief`, `ConstraintSet`, `SourceMap`, `SongState`, `StageResult` and `Diagnostic`.
- `SourceChoice` separates `influence_strength` from `mixture_weight`; mixture weights normalize within a single resolved cell only.
- One canonical source-map shape: role defaults plus whole-cell (section, role) overrides. Overrides replace defaults instead of silently merging.
- Source provenance ID and review status travel with each resolved choice; default status is `research_only`.
- `resolve_source_cell` and `validate_source_map_for_brief` deterministically resolve and validate the full section × role grid.
- `ClockProposal`, `resolve_master_clock` and `MasterClock` resolve each field using its own explicit precedence list. User locks win for their field; conflicts produce diagnostics.
- Basic transport validation exists for tempo, meter and swing. Tonic/tuning semantics remain explicit opaque values until their domain contracts are defined.

Design policy:
- Strictness is retained as a 0..1 field but deliberately has no hidden behavior yet. Its semantics must be settled before it can alter resolution.
- This layer does not promote research-only sources into production. It records review state for a later policy gate.
- It does not infer style semantics, chord qualities, maqam adaptation, or instrument compatibility.
- No existing generator or legacy `generate` behavior is changed.

Initial tests cover version/duplicate validation, constraint separation, source weight normalization, override behavior, research-only preservation, field-specific clock precedence, conflict diagnostics, user locks, missing/unknown precedence and full brief coverage.

- Hard clock proposals are authoritative over soft proposals; mutually conflicting hard proposals fail closed rather than being resolved by arbitrary precedence.
- The dataclasses freeze their top-level fields; nested mappings are contractually read-only but are not yet deep-frozen or serialized canonically.
