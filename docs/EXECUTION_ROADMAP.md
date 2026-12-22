# Execution Roadmap

This roadmap is the project control document. A phase is not complete merely because files exist; its acceptance tests must pass.

**Working branch:** knowledge/import-maqam-daw-source  
**Pull request:** #1 — draft, open, not merged.  
**Latest integrated design:** the existing generate path remains unchanged; the opt-in render-plan path compiles explicit reviewed records into four editable MIDI tracks.

## Current phase status

| Phase | Status | Evidence / remaining gate |
|---|---|---|
| 0. Repository foundation | Implemented and CI-verified | Charter, architecture, contracts, decisions, CI, source archive integrity and safe extraction. |
| 1. First vertical slice | Implemented; DAW audition pending | Deterministic MIDI generator, CLI, local HTTP API, starter melody/groove and tests. FL Studio/Cubase audition has not been performed. |
| 2. Knowledge ingestion | Implemented and CI-verified | Original ZIP preserved; 411 source items + 57 nested harmony children = 468 envelopes; source-family profiles and full read-only audits. |
| 3. Musical event contract | Core contract implemented; strict MIDI boundary added; expressive coverage incomplete | Cents, ticks, explicit notes, rhythm/harmony/bass contracts, arrangement-plan contract, and strict MIDI writer validation exist. Rich ornaments, phrase articulation and full event round-trip remain. |
| 4. Rhythm engine | Generic engine + guarded source staging implemented | 157 source records audited. Grid/lanes/fills are preserved, but source glyphs remain unmapped; expert notation key and lane-specific semantics are required. |
| 5. Maqam knowledge and melody | Schema/registry/resolver implemented; source corpus incomplete | 36 records audited; cents can be staged as tuning candidates, but jins numbering, regional variants, sayr, ghammāz, cadences and ornaments are missing or unresolved. |
| 6. Harmony and bass | Explicit compilers + research-only source normalization + MPE encoding implemented | 24 chord candidates and 33 progression profiles retained. Symbolic formulas are lexed but not harmonically resolved. Bass requires explicit roots/pattern IDs. Harmony/bass MPE encoding has automated tests; DAW/receiver audition remains open. |
| 7. Arrangement engine | Integrated plan compiler implemented; genre-template execution pending | render-plan creates melody/bass/harmony/drums tracks from explicit reviewed definitions. 206 genre cards are audited and preserved, but their natural-language rules/conditionals are not executable. |
| 8. Style intelligence | Not started | Genre traits, blend compatibility, typed constraints and explainable conflict resolution remain. |
| 9. AI proposal layer | Not started | Choose models only after task definition, data/license review, benchmark and deterministic/local fallback. |
| 10. API and user interface | API foundation implemented | Local generation and POST /v1/render-plan exist; persistent projects, job queue, editor/preview UI remain. |
| 11. DAW interchange | MIDI Type 1 and MPE encoding implemented; host validation pending | Target-DAW import/audition, MPE receiver compatibility, MusicXML and project interchange remain. |
| 12. Quality and release | Not started | Golden fixtures, listening evaluation, packaging and release checklist remain. |

## Source audit snapshot

| Domain | Source coverage | Current safe boundary |
|---|---:|---|
| Genre/style | 206 cards | Preserve forms, rules, conditionals, density curves, roles and references; no natural-language rule execution. |
| Rhythm | 157 patterns | Preserve skeleton, fills, grid, lanes and review flags; no global glyph-to-drum mapping. |
| Maqam/scale | 36 records | Preserve cents, octave endpoint, ajnas and alternate upper-jins descriptors; no inferred sayr/jins/cadence behavior. |
| Harmony | 24 chords + 33 progressions | Chord arrays are candidate intervals; progression formulas remain symbolic and unresolved. |
| Taxonomy | 260 leaves | 206 have cards; 54 remain uncovered. |
| Weighted references | 2,014 links | 1,964 resolve to research-only records; 50 remain unresolved for alias/descriptor/missing-record triage. |

No source record has been promoted to production. All 468 adapted envelopes remain research-only until review, provenance, license and schema gates pass.

## Full delivery roadmap and exit gates

| Phase | Deliverable | Exit gate |
|---|---|---|
| 0. Repository foundation | Charter, architecture, data contract, decisions, CI/test baseline | Docs agree; tests run cleanly |
| 1. First vertical slice | Brief validation → maqam lookup → multi-track MIDI | Example MIDI opens and sounds correct in a target DAW |
| 2. Knowledge ingestion | Versioned knowledge packs, lossless adapters, validation reports | Real source archive imports without data loss; audit reports are reproducible |
| 3. Musical event contract | Notes, rests, ornaments, rhythmic events, cents, provenance | Round-trip JSON tests and microtonal tests |
| 4. Rhythm engine | Meter-aware cycles, subdivisions, lane-specific grooves, swing/fills | Reviewed named-cycle fixtures pass across meters |
| 5. Maqam knowledge and melody | Tuning variants, ajnas, sayr, ghammāz, cadences, phrase/ornament rules | Expert-reviewed maqam test suite |
| 6. Harmony and bass | Chord vocabulary, bass roles, maqam-aware harmonic constraints | Reviewed harmonic fixtures; no unsupported Western assumptions |
| 7. Arrangement engine | Section maps, role allocation, density/energy curves, transitions | Full reviewed arrangement fixture passes structural and musical checks |
| 8. Style intelligence | Genre traits, blend compatibility, weighted constraints | Explainable style blend and conflict report |
| 9. AI proposal layer | Optional local model adapters and ranking | Model license, dataset provenance, benchmark and fallback verified |
| 10. API and user interface | Local API, job manager, editor/preview UI | Offline workflow and project persistence |
| 11. DAW interchange | MIDI improvements, MusicXML, DAW-specific templates | Import/export and listening tests in target DAWs |
| 12. Quality and release | Golden fixtures, listening evaluation, packaging | Release checklist signed off |

## Immediate next work

1. **Genre arrangement template compiler:** define a typed, review-gated bridge from form.sections, typical_structure, explicit form.bars, density_curve, and conditionals into the existing arrangement-plan contract. Only 49/206 cards have non-empty bar maps; six have section-key mismatches. Do not infer missing durations or silently rename sections.
2. **Rhythm notation review:** obtain the source notation key. Skeleton/fill strings and lane strings have different alphabets; lane strings mix percussion and pitched parts. Build separate parsers for drum strokes, bass-note patterns and instrumental ostinatos only after the grammar is confirmed.
3. **Maqam source completion:** establish regional/school tuning variants, jins intervals and degree numbering, sayr, ghammāz, cadence and ornament definitions from traceable sources. The current 36 records do not supply the full execution contract.
4. **Harmony source mapping:** review the 24 chord candidates and 33 progression profiles. Confirm chord names/voicings, tonal or maqam context, repeat semantics, bar durations and regional variants before creating executable definitions.
5. **Taxonomy/reference resolution:** research the 54 uncovered taxonomy leaves and classify the 50 unresolved weighted references as aliases, inline descriptors or genuinely missing definitions.
6. **MPE/channel-per-note:** automated channel allocation, pitch-bend isolation, capacity/range rejection, and harmony/bass rendering are implemented. Validate channel-zone behavior and pitch bends in target DAWs/receivers before claiming compatibility.
7. **DAW audition:** import representative output into FL Studio and Cubase, inspect all four tracks, verify timing/tempo/meter and audition actual sound through mapped instruments.
8. **Quality/AI benchmark:** create reviewed golden fixtures and a listening rubric before choosing or training generative models.

## Stop conditions

Do not advance if:
- A generated MIDI file is structurally invalid.
- The output ignores the selected meter or maqam constraints.
- Microtonal pitch information is silently discarded.
- A dependency's code/model/dataset license is unclear.
- A feature is only a UI placeholder but presented as complete.
- A migration could damage or overwrite user knowledge data.
- A source mapping depends on guessed semantics or unreviewed natural-language instructions.

## Implemented engineering details

- The opt-in bass compiler requires explicit bass_root_midi and bass_pattern_id; it never infers roots from chord names or Roman numerals.
- Harmony compilation uses explicit cents intervals, inversions, chord IDs and durations. Microtonal harmony and bass use MPE channel-per-note encoding with explicit lower/upper zones; automated tests cover allocation and fail-closed capacity/range behavior, while external receiver compatibility remains unverified.
- The source harmony lexer preserves symbolic Roman-degree tokens and repeat markers but never infers pitch, chord quality, key, function or duration.
- The opt-in render-plan compiler coordinates reviewed maqam tuning/Sayr/cadence data, explicit harmony progressions, explicit bass patterns/roots, and reviewed rhythm stroke grids into four editable MIDI tracks.
- The original generate path is unchanged. No external DAW audition or musical/legal certification is claimed.


## Completion control

The authoritative cross-workstream checklist, dependency order, external evidence requirements, and definition of done are maintained in [COMPLETION_CONTROL_LEDGER.md](COMPLETION_CONTROL_LEDGER.md). Update that ledger together with this roadmap whenever a workstream changes status.

No phase may be marked complete solely because a parser, schema, UI, or test exists. Source semantics, expert review, provenance/license evidence, generated-artifact inspection, and target-DAW audition are separate acceptance gates. External review and hands-on DAW listening cannot be simulated or claimed by CI.

**Latest docs-control update:** completion ledger added on commit `9f0b487c5eb52e4a1e84305f60f9a5bd95f50320`. The baseline code CI evidence remains on earlier commits; do not treat this docs-only commit as a fresh code verification.


## New architecture integration — composition orchestration

The user-supplied `engine-architecture.yaml` v0.2 has been inspected in the newly uploaded ZIP and mapped against existing repository code. The newly uploaded ZIP differs from the older archive already in the branch; a separately versioned binary addition and file-by-file diff remain pending. See [ENGINE_ARCHITECTURE_INTEGRATION.md](ENGINE_ARCHITECTURE_INTEGRATION.md).

This adds a target orchestration layer above the existing deterministic render-plan compiler. It does not replace the compiler or authorize changes to the legacy generate path.

### Execution sequence

1. **Contract foundation:** versioned SongBrief, SourceMap, SongState, StageResult, diagnostics, constraints and knowledge-version identity.
2. **Blend/clock:** section × role source map, normalized mixture semantics, conflict registry and field-specific shared-clock resolver.
3. **Structure:** typed sections, exact duration semantics, free-time and transition contracts.
4. **Musical engines:** finish reviewed chord/progression, rhythm and maqam semantics, then connect typed harmony/rhythm/melody generation.
5. **Arrangement/performance:** executable role rules, instrument ontology, playability, techniques, humanization and MPE.
6. **Stateful editing:** locks, scoped rerolls, swap/transfer/morph, undo/redo and explain report.
7. **Production/rendering:** MixPlan, effect-chain vocabulary, project/stem/audio adapters.
8. **Evaluation:** golden-song corpus, regression checks, listening rubric and FL Studio/Cubase audition.

The source architecture contains unresolved contradictions around strictness, source-map shape, mixture weights and master-clock ownership. Resolve these in contracts before implementation. C19 in the completion ledger tracks this work separately from the existing engine workstreams.


### C19 implementation progress

The first executable contract/resolver slice is now in `src/maqam_stream/orchestration.py` with tests in `tests/test_orchestration.py`. It provides versioned immutable top-level contracts, role defaults plus section/role overrides, separate influence and mixture semantics, full brief-grid validation, field-specific clock precedence, user locks and conflict diagnostics.

Next:
1. Add strict JSON serialization/deserialization and schema fixtures.
2. Connect source-map choices to actual genre knowledge records with research/approved eligibility policy.
3. Define clock field semantics for tonic/tuning and section-level tempo/meter changes.
4. Implement typed stage runner and immutable state transitions.
5. Add explainability and state/version history before scoped rerolls.


### C19 — implemented orchestration follow-through

The orchestration foundation now includes:
- Deep-frozen nested contract data and strict integer seed validation.
- Knowledge-index-backed source-map binding with production fail-closed behavior and explicit research inspection mode.
- Deterministic stage execution with stable stage seeds, immutable state lineage, scope locks/unlocks and machine-readable explain reports.
- A review-gated genre structure compiler that requires explicit bar counts and does not guess missing section durations or execute unreviewed natural-language rules.

The new structure compiler does not make the 206 imported cards production-ready. The source archive remains research-only, and source semantics still require expert review. Explicit user bar overrides can fill missing values for a particular plan but are not written back into source knowledge.

**Next execution work:** define a typed, versioned density/energy schema; settle tonic/tuning and section-clock semantics; then connect reviewed harmony, rhythm and maqam definitions to typed stage functions and the existing render-plan compiler. MPE and external DAW audition remain separate acceptance gates.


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


## Latest verified CI checkpoint

Branch HEAD c9cc01d526250d4f9a340cfc5d2051728efff881: 315 unit tests passed; the existing example MIDI generation smoke test and MIDI Type 1 header check passed; repository source-archive validation passed. This does not mean the newly attached v2 ZIP has been committed—the v2 archive remains separately audited and its binary still needs repository import/versioning.

StageResult now stores the exact execution scope as part of its immutable provenance and project save/load format, so lock boundaries remain auditable after restore.
