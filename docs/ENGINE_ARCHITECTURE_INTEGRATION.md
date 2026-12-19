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


## Second executable orchestration slice — implemented

The initial contract layer has been hardened and connected to the knowledge index.

- Nested mappings in ConstraintSet, SourceMap, ClockProposal, MasterClock, and StageResult are recursively frozen; callers cannot mutate contract state through nested dictionaries/lists.
- SongBrief now rejects boolean, float and string seeds rather than coercing/truncating them. Contract arrays are validated as strings.
- ClockProposal.hard must be an actual boolean.
- resolve_source_map_knowledge binds every section × role style choice to an exact genre knowledge envelope. The knowledge index, not caller-supplied review_status, decides eligibility. Production mode fails closed for research-only, ambiguous, missing or blocked records; research mode returns traceable bindings and diagnostics.
- src/maqam_stream/pipeline.py adds deterministic stage seeds, pure stage callbacks, immutable child-state transitions, lock/unlock snapshots, stable explain reports and fail-before-commit JSON payload validation.
- src/maqam_stream/structure.py adds a review-gated genre form compiler. It uses explicit section names and explicit positive bar counts only. Missing durations fail closed unless supplied as explicit user overrides. It does not execute natural-language rules, conditionals or density curves.
- Tests added in tests/test_pipeline.py and tests/test_structure.py; orchestration regression tests expanded.

Remaining boundaries:
- No source record is promoted by these modules. The actual imported genre corpus remains research-only until its review/provenance/license gates pass.
- Genre structure execution is therefore available only for records that are already production eligible; the current source cards do not become production templates automatically.
- Energy/density values are not inferred. They must be supplied explicitly until a reviewed density-curve schema exists.
- Tonic/tuning domain semantics, section-level meter/free-time timing, full musical stage engines, performance/MPE, production rendering, golden-song evaluation and DAW audition remain open.


## Style blend compatibility slice

Added src/maqam_stream/blend.py and tests/test_blend.py.

- Pairwise style compatibility is represented by explicit, provenance-linked BlendCompatibilityRule records.
- A missing pair rule fails closed by default; inspection mode can return a BLEND_RULE_MISSING diagnostic without inventing a score.
- Blocked or incompatible pairs fail; production resolution requires reviewed/approved rules.
- Mixture weights and influence strengths remain separate and are not collapsed into an undocumented "effective" score.
- The resolver covers every section × role cell in the brief.
- No compatibility matrix has been invented for the 206 imported genre cards. Until reviewed rules are supplied, multi-style blends cannot be certified for production.


## Instrument performance and humanization foundation

Added src/maqam_stream/performance.py and tests/test_performance.py.

- Explicit InstrumentProfile defines pitch range, polyphony, technique set and microtonal/pitch-bend capability; no instrument capabilities are guessed.
- PerformanceEvent preserves exact pitch in cents, onset, duration, velocity, technique, articulation and lock state.
- validate_performance enforces pitch range, technique availability, microtonal capability/bend range and simultaneous polyphony.
- humanize_performance applies bounded deterministic timing, duration and velocity variation from a fixed seed; locked events remain unchanged and the result is revalidated.
- This is a performance contract/validator, not an acoustic instrument model, articulation synthesizer, MPE renderer or DAW audition.


## MPE microtonal polyphony foundation

Added src/maqam_stream/mpe.py and tests/test_mpe.py.

- MPETrack implements a MIDI 1.0 lower-zone channel-per-note renderer with configurable member channels and pitch-bend range.
- Simultaneous notes receive separate member channels; channels are reused only after the previous note ends.
- Per-note cents offsets are represented with independent pitch-bend messages; note-off resets the member channel bend.
- Channel exhaustion and bend-range overflow fail closed rather than quantizing or discarding microtonal pitch.
- The MPE track can be included in the existing Type 1 MIDI container after render_events has been called.
- This establishes a software rendering foundation, not proof of receiver/DAW MPE compatibility. FL Studio/Cubase import and playback audition remain mandatory.


### MPE arrangement integration update

The existing render-plan arrangement compiler now emits its harmony role through MPETrack rather than the semitone-only harmony renderer. It accumulates all section harmony events and allocates independent member channels across the full song, preserving simultaneous cents offsets. The current allocation reserves lower-zone channels 2–9 for harmony, channel 10 for GM drums, channel 14 for melody, upper-zone channel 15 for bass, and channels 1/16 as the two MPE masters. Neither master channel is reused for melodic/bass note events.

The harmony MPE zone currently has eight member channels; arrangements requiring more than eight simultaneous harmony notes fail closed. Bass remains semitone-only. This integration is software-tested only; external DAW/device playback is still unverified.


### Dual-zone MPE update

The arrangement compiler now renders both harmony and bass with MPE:
- Harmony: lower zone, master channel 1, member channels 2–9 (eight simultaneous notes).
- Bass: upper zone, master channel 16, member channel 15 (monophonic bass lane).
- Drums: channel 10.
- Melody: channel 14, isolated from both MPE master channels.
- The two zones use separate RPN configuration and member-channel pitch bends. Bass no longer needs to discard quarter-tone offsets in the integrated arrangement compiler.

The standalone semitone-only render_bass/render_progression helpers remain conservative for non-MPE callers. The arrangement-level MPE output is covered by automated MIDI tests; DAW/device audition is still not verified.


### Structure-to-arrangement adapter

Added arrangement_sections_from_structure in structure.py. It converts a validated genre form into the existing render-plan section schema only when every section has explicit harmony progression ID/root, bass progression ID, melody events and energy. It preserves the compiled section order and bar counts, rejects missing/extra section bindings and never creates musical material or energy defaults.


## Architecture v0.2 follow-through: probability, section clock and history

- probability.py implements seeded weighted sampling with explicit hard eligibility, ordered conditional multipliers, normalized probabilities and per-candidate decision traces. Candidate order is canonicalized by ID; no source weights or musical preferences are invented by the engine.
- orchestration.py now resolves one meter per section. User locks override proposals, hard proposals beat soft precedence, conflicting hard proposals fail closed, and losing proposals produce diagnostics. MasterClock can carry section meter decisions and expose meter_for(section).
- pipeline.py now accepts a non-negative reroll_index. The same brief/state/stage/index reproduces the same seed; a different reroll index creates a distinct deterministic take without changing the brief.
- history.py adds immutable snapshots, parent/child version nodes, branching after undo, explicit redo branch selection, checkout and machine-readable version-tree explanations.
- Tests added for weighted probability, per-section meter precedence/locks, reroll seeds and branch-aware undo/redo.

Still not implemented: source-driven probabilities/conditionals for each musical engine, automatic style role-map generation, full master-clock tempo/grid/swing/key adaptation, source-backed density and structure sampling, and full remix operations such as transfer_style, morph and extend/cut. The current history manager stores actual SongState snapshots but does not yet serialize a portable project file.


## Clock adaptation and architecture source preservation

- clock_adaptation.py now handles explicit 1x/half-time/double-time pattern BPM relations, exact rational grid-position translation, explicit tick rounding, user→drums→master swing ownership, and equal-tempered tonic transposition in cents.
- Tempo adaptation rejects ratios other than 1, 2 or 0.5; grid translation preserves exact fractions and refuses unrepresentable ticks unless a rounding policy is supplied.
- The exact engine architecture v0.2 YAML has been preserved as knowledge/source/engine-architecture-v0.2.yaml. Its original design_only status and open questions are retained; it is a design contract, not proof that all stages are implemented.
- tests/test_clock_adaptation.py covers tempo relation, rational grid mapping, swing precedence and tonic transposition.


## Remix operations slice

Added remix.py and tests/test_remix.py:
- swap_roles exchanges effective source cells across all brief sections and preserves section overrides.
- shift_source_weight changes one source's mixture share in one cell without changing influence_strength.
- transfer_role_style replaces one section/role source explicitly; the source remains research-only by default until the knowledge gate verifies it.
- morph_role_sources creates an explicit linear source-weight transition across sections.
- resize_structure_bars and replace_structure_sections implement explicit extend/cut/reorder operations with positive user-supplied bar counts; no duration is invented.
- These operations return new immutable SourceMap/GenreStructurePlan values. Commit them with history.commit_version to retain branch-aware undo/redo.

Not yet implemented: automatic invalidation/re-execution of dependent downstream stages after each remix, transfer_style from an existing song's performance content, and portable project serialization.


## Integrated engine session

Added src/maqam_stream/engine.py and tests/test_engine.py.

- start_session validates the full section × role map, binds every selected style to KnowledgeIndex records, enforces production eligibility, and checks pairwise style compatibility before creating the root state.
- Research mode is explicit; research-only records remain traceable and diagnostics are retained.
- run_engine_stage connects the deterministic stage runner to the session's version history.
- apply_source_map_remix atomically applies a source-map transformation, re-runs knowledge/blend gates, creates a child state, and clears stale stage outputs so dependent stages must be regenerated.
- undo_session, redo_session and checkout_session restore snapshots and revalidate their source bindings; the blend rulebook is retained across history navigation.
- Locked scopes block remix operations.


## Source-backed tonal scale compiler

Added scale.py and tests/test_scale.py.

- Adapts the existing maqam source profile's cents array into an explicit ScaleDefinition, retaining the octave endpoint, microtonal flag, review status, provenance ID, verify flag and TODO note.
- Builds absolute pitch tables from a chosen MIDI root without rounding cents offsets.
- Production generation is blocked for unreviewed source scales; research inspection preserves approximate labels and caveats.
- The Pelog approximate source fixture is retained as 0, 120, 270, 540, 670, 800, 950, 1200 cents; no claim is made that these are authoritative gamelan tunings.


## Role-to-card field map

Added role_profiles.py and tests/test_role_profiles.py. It formalizes the role-specific field map for drums/percussion, bass, harmony, pad, melody, vocal, FX and production. Role extraction filters instrument entries by their declared role, exposes only explicitly mapped fields, records missing fields, supports an explicit take subset, and preserves source record/review provenance. Unknown roles and fields outside a role's map fail closed. This is a first normalized mapping layer; rhythm lane-to-role semantics and instrument identity/technique resolution remain unresolved.


### Role-profile binding integrated into sessions

The integrated engine now resolves each exact knowledge envelope ID through KnowledgeIndex.lookup_knowledge_id and extracts the role-specific fields declared in role_profiles.py. SourceChoice.take is carried through the knowledge binding, so each section/role cell retains its selected field subset, mixture weight and influence strength. Role profiles are refreshed after remix and history navigation; an unsupported role cannot silently receive a generic profile.


## Scale-backed melody execution

melody.py now converts its generic phrase-contour output into absolute-cent PerformanceEvents using ScaleDefinition.pitch_class_cents. The generated line is deterministic by seed, clipped to the next onset to avoid unintended overlaps, and validated against the explicit InstrumentProfile. Production mode requires an approved scale; research mode can inspect approximate/unreviewed scales without promoting them. This is still a generic contour grammar—not a reviewed maqam sayr/jins/cadence interpreter, ornament library or lyric prosody engine.


## Source-driven arranger foundation

Added arranger.py and tests/test_arranger.py. It reads explicit instrument-role entries from bound role profiles, filters by declared role, always includes core instruments unless user-muted, and selects common/optional instruments only when the user supplies explicit inclusion probabilities or overrides. Conditional rules can modify inclusion weights per section/context; every result records probability, reason, source style/record, techniques and blend weights. Missing optional probabilities are diagnosed rather than guessed. This does not yet resolve instrument IDs to actual sample libraries or synth patches.


Duplicate instrument IDs contributed by multiple style sources are currently kept as separate source contributions and diagnosed; they are not silently collapsed into one physical track until identity-core/flexible-field merge semantics are reviewed. Unknown probability/user-override IDs are rejected.


## Structured intent candidate parser

Added intent.py and tests/test_intent.py. It accepts one to four explicit candidate briefs, each with style IDs, a complete section×role SourceMap, confidence and explanation; it preserves hard/soft constraints and open questions. It validates source-map coverage and ensures every selected source style is declared by that candidate. Natural-language understanding remains the calling model's responsibility; this module does not pretend to parse free text.


## SongBrief v0.2 intent coverage

SongBrief now also carries weighted style preferences, mood tags, a BPM target or range, tonic, maqam/scale ID, vocal requirements, lyrics payload, references and arrangement strictness. All fields are validated and included in canonical serialization/state identity. Structured intent candidates can provide candidate-specific style weights. These are user intent values only; the master clock and musical engines still decide whether the requested tempo/tonic/maqam can be satisfied without violating reviewed source constraints.


### Requested maqam/scale binding

The integrated engine now resolves SongBrief.maqam through KnowledgeIndex and builds a ScaleDefinition only after the same research/production review gate. The exact source cents, approximation label, verify flag and TODO metadata remain attached. A requested scale that is unknown or not production-eligible blocks production session creation; research mode can still inspect it. Exact scalar tempo and tonic preferences can be extracted as master-clock locks; a tempo range remains a preference, not an arbitrary fixed BPM.


### Brief style weights → source map

Added opt-in build_source_map_from_brief_styles. It uses SongBrief.style_weights as the default mixture for every declared role, accepts explicit per-role take and per-style influence-strength overrides, and leaves review_status research_only by default. The helper never auto-promotes sources and does not override section-specific SourceMap cells.


### Snapshot immutability hardening

StageResult now freezes nested payload mappings/sequences and diagnostics; SongState validates and freezes stage-result collections, locked scopes and parent identity. Version history therefore retains read-only state snapshots rather than mutable references.


## Portable project persistence

Added project_io.py with JSON export/import for complete EngineSession state: SongBrief, SourceMap, MasterClock and section meters, StageResults, locks, BlendRuleBook, all VersionTree nodes/snapshots and the active branch. Restore validates history parent/child integrity and re-runs source, role, scale and blend eligibility gates for every saved branch before exposing the active session. It does not serialize derived bindings as trusted facts; they are rebuilt from the current KnowledgeIndex.


### Unified clock resolution from intent

resolve_brief_master_clock now combines explicit SongBrief BPM/tonic locks with source proposals and section-specific meter proposals/locks. A scalar BPM is an exact user lock; a BPM range is retained as a preference and does not silently collapse to an arbitrary tempo. Section meter decisions remain separately attributable.


### Session-to-MIDI render bridge

Added session_renderer.py. It checks the arrangement plan against the active SongBrief and MasterClock (title, section order, exact/ranged tempo, tonic when numeric, maqam ID, global/section meter support), blocks research-mode sessions, and runs the existing reviewed-record MIDI compiler as a recorded renderer stage. The current arrangement compiler has one global meter; section-specific meter changes are explicitly rejected until renderer support exists.

StageResult now stores the exact execution scope as part of its immutable provenance and project save/load format, so lock boundaries remain auditable after restore.
