# Implementation Status

**Last updated:** 19 December 2026  
**Working branch:** `knowledge/import-maqam-daw-source`  
**Pull request:** #1 (draft, open; not merged)

## Implemented foundation
- [x] Project charter, master architecture, data contract, roadmap and decision log
- [x] Deterministic multi-track MIDI prototype, local CLI and loopback-first HTTP API
- [x] Starter melody contour and meter-aware generic drum groove
- [x] Source-preserving JSON/YAML importer, including multi-document YAML and keyed rhythm/maqam maps
- [x] Versioned maqam and rhythm structural schemas and review-gated JSON registries
- [x] Safe ZIP restoration with path traversal and symbolic-link protections
- [x] Original MAQAM DAW archive stored unchanged at `knowledge/source/maqam-daw-knowledge.zip`
- [x] Source-linked common adapter envelope for genre, rhythm, maqam, harmony, arrangement, and unknown records
- [x] Keyed harmony expansion: 24 chord and 33 progression child records linked to the preserved harmony parent
- [x] Explicit interval-cents chord schema, inversion-aware chord voicing compiler, sequential progression compiler, and equal-temperament MIDI renderer with a fail-closed microtonal boundary
- [x] Source-specific normalized profiles for 206 genre cards, 157 rhythm patterns, and 36 maqam/scale records
- [x] Review-gated local knowledge index with production-only defaults, explicit research access, ambiguous-ID handling, and exact-envelope gate
- [x] Adapter/index unit tests for classification, source preservation, deterministic IDs, nested harmony links, profile mapping, grouping, and production gating

## Audited source inventory
- 206 genre/style cards
- 157 rhythm patterns
- 36 maqam/scale records
- 24 chords and 33 progressions
- 20 taxonomy families and 260 leaf paths; 206 covered and 54 without cards
- 411 imported source items and 4 expected structural no-ID warnings

The archive validator's declared structural/cross-reference checks passed. This is not expert musical verification. TODO, verification, missing-reference, incomplete-provenance and licensing flags remain meaningful and must not be erased.

## Verified CI
- Source archive workflow run `50176540688`: success. ZIP integrity, safe extraction, 411-item inventory and 4-warning assertions all passed.
- Unit/MIDI workflow run `50176540716`: success. Unit tests, example MIDI generation and MIDI header verification all passed.
- Adapter classification and full-inventory coverage passed on commit `c32683b14148f1ed8d95141796a9248480999aa0`: 411/411 source items retained; categories were 208 genre, 157 rhythm, 36 maqam, 1 harmony container, and 9 unknown manual notes. Production-eligible count was 0.
- Full-inventory adapter CI passed on commit `40449b6c75aae4d794342b0aadb18e68fd2303b8`: 411 parent/source records plus 57 nested harmony children = 468 envelopes; 24 chords and 33 progressions verified.
- Source-profile mapping and full-inventory CI passed on commit `ffe9146f5744ef6c63f6b72351a1730ab4aabbc8`: unit/MIDI run `50178913611` and source archive/profile run `50178913513`. The archive job verified exactly 206 genre profiles, 157 rhythm profiles, 36 maqam profiles, 24 chord children, 33 progression children, and 468 total envelopes.
- Review-gated knowledge index CI passed on commit `d830622cbc27d6f94d1cdeb2a70ea075f8a68a45`: unit/MIDI run `50179454684` and full archive/index run `50179455269`. It verified 468 research records, zero production records, and explicit `blocked` versus `research_only` lookup behavior.
- Weighted genre reference graph CI passed on commit `8e2c7a1ab1a297721ade8a594144c801200a7e47`: archive run `50179820680` resolved 14 weighted Muwashshah rhythm/maqam/harmony links, all correctly marked `research_only`; unit/MIDI run `50179820686` passed.
- Full-archive reference audit passed on commit `a4fca122f7c6d8e2f0e4c24173fee16221b0bb15`: 2,014 weighted references across 206 genre cards; 1,964 resolve as research-only and 50 remain unresolved for alias/descriptor/missing-record triage.
- Generator-facing resolver CI passed on commit `8a94f0125bbcf9f0675135150f1c8624c8f9906d`: archive/index run `50180469857` and unit/MIDI run `50180469849`. The full archive resolved 468 records; `rast` was blocked as unreviewed and the generator explicitly selected the starter seed fallback. Synthetic tests also verified that an approved, traceable source scale can be used after cents validation.

## Adapter boundary
The adapter creates lossless source-linked envelopes, genre/rhythm/maqam staging profiles, and individually expands keyed harmony definitions; it does not yet translate these staging profiles into executable engine events. Production eligibility is deliberately conservative: a record must explicitly be reviewed/approved and have non-placeholder structured provenance including source ID, locator and license. This software gate does not certify musical correctness or legal rights.

- Harmony compiler CI on code commit `000fe1e3b046d5a0d16f7abbeadce9a0cf102efd`: Python/MIDI run `50189969002` and source archive run `50189969036` both succeeded. The earlier pre-fix run `50189931988` failed during the test run; the corrected commit above passed both workflows.

## Harmony execution slice
`maqam_stream.harmony_schema` validates explicit chord intervals, inversions, progression chord IDs, durations, provenance, confidence and review status. `maqam_stream.harmony` compiles exact absolute cents events, supports inversion and deterministic sequential progressions, and writes MIDI only when all tones are semitone-aligned. Microtonal polyphonic chords are rejected rather than flattened because the current writer has one pitch-bend channel per track. Source chord/progression records are not auto-promoted; Roman-numeral strings remain unresolved.

## Remaining engineering work
1. Extend the review-gated resolver pattern to source rhythm execution and richer genre arrangement constraints; keep production access closed until expert review and provenance/license checks pass.
2. Convert reviewed genre profiles into style/arrangement constraints without flattening nested information.
3. Translate rhythm skeletons into executable stroke grids only after D/T/k/dot semantics and meter units are validated.
4. Convert maqam source profiles into tuning variants, ajnas, sayr, ghammāz and cadences only when source data supports each field.
4. Map source chord/progression vocabularies into the explicit harmony contract only after source fields, voicings, regional variants and semantics are reviewed.
5. Map arrangement patterns into section/role/instrumentation plans, preserving unknown fields.
6. Build source-specific validation reports and expert-review queues; do not auto-promote records.
7. Connect only reviewed, licensed and schema-valid records to generation resolvers.
8. Add MPE/channel-per-note allocation and real DAW import/audio audition.
9. Select/train AI components only after measurable benchmarks and dataset/license review.

## Explicit limitations
- The current generator is deterministic/rules-based, not a trained AI model.
- Built-in maqam seeds are starter approximations; the phrase grammar is generic, not sourced maqam sayr.
- The drum groove is generic, not an expert-validated named iqa'.
- The legacy `generate` command still uses bass/harmony scaffolds; the separate `render-plan` path uses explicit reviewed harmony progressions and bass patterns.
- Microtonal pitch bend currently targets a monophonic lead.
- No DAW audition has been performed or claimed.


## Bass execution slice

An opt-in bass pattern compiler now exists in `maqam_stream.bass`. It validates explicit monophonic patterns, structured provenance, review status, pattern length, cents offsets, velocity and timing. Progression steps must explicitly provide both `bass_root_midi` and `bass_pattern_id`; no root is inferred from chord names or harmonic shorthand. The renderer accepts semitone-aligned notes and refuses microtonal output pending a safe pitch-bend/MPE design. The default generator remains unchanged. Dedicated tests cover compilation, MIDI rendering, review gates, missing roots, unknown patterns, duration bounds, overlap, and microtonal refusal.


## Source harmony semantic mapping (research-only)

The archive CI now prints the exact 24 chord IDs/names/semitone arrays and all 33 progression source units. The source adapter exposes chord semitone arrays as candidate cents intervals with an explicit review-required flag, and tokenizes progression symbols while preserving raw text, suffixes, and repeat markers. No Roman-numeral-to-pitch mapping or duration inference is performed. Source records remain research-only and the default generator is unchanged.


### Latest verified CI — source harmony candidates and bass engine

- Python tests, example MIDI generation, and MIDI header verification passed on run `50202139333`.
- MAQAM DAW source archive, harmony audit, full source inventory, and adapter/index coverage passed on run `50202139279`.
- Harmony audit confirms 24/24 chord arrays pass structural candidate checks and 33/33 progression profiles are retained.
- The 181 progression tokens in the source currently tokenize as `symbolic_unresolved`; no token is silently resolved to pitches or durations.
- The archive remains unchanged, all 468 knowledge envelopes remain research-only, and production eligibility remains zero.


## Integrated arrangement compiler

Implemented `maqam_stream.arrangement` and the `maqam-stream render-plan` CLI command. The compiler requires reviewed/approved embedded maqam, harmony, bass, and rhythm records with structured provenance. It connects tuning variants and optional Sayr/cadence constraints to explicit melody events, sequences harmony and bass progressions with exact section-duration checks, renders rhythm subdivisions using a caller-supplied sound-to-MIDI map, and writes four editable MIDI tracks. Microtonal melody uses the existing monophonic pitch-bend channel; microtonal harmony/bass fail closed. Dedicated end-to-end tests cover MIDI output, review gates, meter mismatch, duration mismatch, cadence mismatch, missing drum mappings, and microtonal refusal. The existing `generate` command is unchanged.

Boundaries: source YAML records are not automatically promoted or translated; the plan must contain explicitly reviewed definitions. Current harmony/bass duration contracts use integer quarter notes, so section durations must resolve to whole quarter-note counts. Automatic jins transitions, ornament realization, MPE, and external DAW audition remain future work.


### Latest integrated arrangement verification — 19 December 2026

- Commit: `9b65da43851d3069f76f67b261c0533b733c5210`.
- Python workflow run `50416555635`: success; 142 unit/integration tests passed, including end-to-end arrangement compiler and local API render-plan tests.
- Source archive workflow run `50416555621`: success; original ZIP integrity, safe extraction, harmony field audit, inventory, and adapter/index coverage passed.
- The integrated plan is available through both `maqam-stream render-plan` and `POST /v1/render-plan`.
- The original `generate` path remains unchanged. No external DAW audition or independent legal/musical certification is claimed.

- CLI smoke test for `maqam-stream render-plan` passed; the local API endpoint was also exercised end-to-end.


## Latest source progression and maqam audit — 19 December 2026

- Branch commit: `98f286d1a8ead46ecbeaafc3d89c6ed435c094dc`.
- Added a lossless symbolic progression formula lexer for hyphen-delimited formulas such as `i-bVII-bVI-V`; it retains unknown/empty terms and never assigns pitches, chord qualities, durations, or MIDI notes.
- Added a read-only CI audit of every source maqam record and its exact fields.
- Python/MIDI workflow run `50418800790`: success; 144 tests passed, example MIDI generated, and MIDI header verified.
- Source archive workflow run `50418800820`: success; ZIP restoration, harmony audit, all 36 maqam records, source inventory, and adapter/index coverage passed.
- Current maqam source snapshot: 36 records; 36 cents arrays include the 1200-cent octave endpoint; 9 microtonal flags; 12 ajnas fields; 3 alternate-upper-jins fields; 4 verify/TODO records; no sayr, ghammāz, cadence, or ornament fields.
- The existing resolver's octave-endpoint handling is already tested. No source record was promoted; production eligibility remains closed.


## Latest rhythm source audit and lossless staging — 19 December 2026

- Branch commit: `ce1a857681623d871d1feed368983a12df0d2911`.
- Added a full read-only audit of 157 rhythm records, including skeleton/fill glyphs, grid labels, lane maps, meter values, TODO/verify flags, and empty patterns.
- Extended rhythm staging profiles to preserve `grid`, `lanes`, raw `tempo_range`, `notes`, `todo`, `verify`, `feel`, and `swing_ratio`; these are not translated into executable events.
- Added regression tests and CI equality checks for all 157 rhythm profiles versus their original payload fields.
- Python/MIDI workflow run `50419507628`: success; 144 tests passed and example MIDI/header checks passed.
- Source archive workflow run `50419507564`: success; archive restore, harmony/maqam/rhythm audits, inventory, and adapter/index checks passed.
- Rhythm audit: 157 patterns; 130 `verify: true`; 37 TODO; 10 empty/zero-step skeletons; zero explicit stroke/event arrays. Skeleton/fill and lane alphabets are distinct and remain unmapped.
- All 468 knowledge envelopes remain research-only; no source records were promoted.


## Latest genre arrangement audit and lossless staging — 19 December 2026

- Branch commit: `db0d13d78b0931d8690587c5ca575dd5a23b94ff`.
- Added a read-only audit of exactly 206 genre/style cards (excluding the reusable card template).
- Extended genre staging profiles to preserve raw tempo/meter, form bars, arrangement density curves, origin, mixes, verify/notes flags, and the existing rules/conditionals/instrument roles.
- Added CI equality checks for these source fields across all 206 cards and focused regression tests.
- Python/MIDI workflow run `50419994262`: success; 144 tests passed and example MIDI/header checks passed.
- Source archive workflow run `50419994276`: success; original archive, harmony/maqam/rhythm/genre audits, inventory, and adapter/index checks passed.
- Genre audit: all 206 cards have 2–6 arrangement rules, 1–8 form sections, and 2–10 instrument-role entries; 93 TODO and 111 verify flags remain.
- Nine tempo records require review; no source arrangement rule or conditional was executed. All 468 envelopes remain research-only.


## Latest form-duration cross-check — 19 December 2026

- Branch commit: `e3962bc13d0cffce2fb5bea3ce5486dd7cdf6c0f`.
- Python/MIDI workflow run `50420212322`: success; 144 tests passed.
- Source archive workflow run `50420212328`: success; all read-only source audits and 206-card genre profile checks passed.
- Genre duration audit: 49/206 cards have non-empty `form.bars`; 157 have no explicit bar counts. All 206 contain a density curve.
- Six cards have section-key mismatches between form sections and bar/density maps. They remain unresolved; no aliases, section names, or durations were invented.


## Completion control ledger — 19 December 2026

- Added `docs/COMPLETION_CONTROL_LEDGER.md` as the authoritative cross-workstream checklist.
- It tracks 18 workstreams from source ingestion through chords/progressions, rhythm, maqam, genre arrangement, style/AI, UI, DAW interchange and release.
- It distinguishes implemented software from verified software, research-only source data, expert-review blockers and hands-on DAW acceptance.
- The ledger preserves the rule that no source records are promoted without traceable provenance, license evidence, schema validation and qualified review.
- The ledger is a documentation/control update, not evidence that the remaining musical, MPE, UI, AI or DAW tasks are complete.
- Latest documentation commits: `9f0b487c5eb52e4a1e84305f60f9a5bd95f50320` (ledger) and `fe56fefd94e510fea7d35882d7e1b2c827d97f74` (roadmap link).
- No workflow run is recorded yet for these documentation commits. The last verified code evidence remains Python/MIDI run `50420329221` and source archive audit `50420212328`, on the preceding code state.


## Engine architecture v0.2 source integration — 19 December 2026

- Preserved and reviewed the user's `engine-architecture.yaml` v0.2. The standalone YAML exactly matches the copy embedded in the newly uploaded ZIP. The newly uploaded ZIP differs from the older archive already stored in the branch and has not yet been copied into the repository as a separately versioned binary.
- Added [ENGINE_ARCHITECTURE_INTEGRATION.md](ENGINE_ARCHITECTURE_INTEGRATION.md), mapping each proposed pipeline stage to existing code and remaining gaps.
- Added `knowledge/source/ENGINE_ARCHITECTURE_SOURCE.md` to record source identity and provenance.
- The architecture is accepted as the target direction for planning, not as an implemented feature set.
- Existing code foundations include the knowledge bridge/index, weighted genre references, explicit musical compilers, deterministic render-plan compiler and MIDI export.
- Not implemented as one integrated system yet: natural-language intent parser, per-role/per-section blend resolver, full master-clock resolver, complete structure planner, typed orchestration state, locks/remix history, explain report, production renderer and golden-song evaluation.
- Identified design conflicts to resolve before coding: strictness semantics, source-map shape, strength versus normalized mixture weights, field-specific clock precedence, role-level tonal incompatibility, and exact free-time/polymeter/grid timing.
- No runtime code was changed in this source-integration step. No new CI verification is claimed.


## Orchestration contract/resolver implementation

- Added `src/maqam_stream/orchestration.py` with versioned SongBrief, ConstraintSet, SourceMap, SongState, StageResult, Diagnostic, source-choice resolution, field-specific master-clock resolution and basic transport validation.
- Added `tests/test_orchestration.py` covering the initial contract and resolver behaviors.
- Mixture weight normalization is independent from influence strength. Section/role overrides replace the default cell. User clock locks override proposals; field conflicts are surfaced.
- Research-only status is retained in resolved source choices; no automatic production promotion occurs.
- Strictness remains stored but intentionally has no execution semantics until the architecture ambiguity is formally resolved.
- GitHub Actions CI is the verification authority; current-head runs are tracked separately.

- Hard clock proposals override soft proposals; conflicting hard proposals fail closed. Nested contract mappings are now recursively frozen.
- Test source was corrected after review; the GitHub Actions workflow is not configured to run on this feature branch's direct pushes, and no CI run has yet verified these commits.


- Added canonical JSON-compatible `song_brief_to_dict/from_dict` and `source_map_to_dict/from_dict` helpers. Source-map overrides serialize as stable records rather than JSON object tuple keys; parser rejects unknown fields and duplicate override cells.
- Added round-trip and invalid-input tests for these serialization contracts.
- Updated the Python test workflow to run on this development branch. Latest Python test and source-audit runs were queued when last checked; results are not yet available.


## Orchestration hardening and executable follow-through

- Recursively froze nested contract mappings and payloads; tightened SongBrief seed and field validation and ClockProposal boolean validation.
- Added resolve_source_map_knowledge, binding every section/role style source to a concrete KnowledgeIndex envelope. Production binding fails closed; research-only bindings are traceable and carry diagnostics. Caller status labels do not grant production eligibility.
- Added deterministic pipeline.py: stage-specific reproducible seeds, pure transform callbacks, atomic child-state transitions, state lineage, scope locks/unlocks and explain reports.
- Added structure.py: a review-gated genre structure compiler using explicit source section order and positive bar counts. Missing bars are never guessed; optional user overrides are explicit and traceable. Density curves and free-form conditionals are not executed.
- Added tests for immutability, strict seed parsing, source-map eligibility, stage determinism/locks/lineage, and structure duration failure/override behavior.
- These changes are on knowledge/import-maqam-daw-source; CI for the latest source commit must pass before this slice is marked verified.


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
