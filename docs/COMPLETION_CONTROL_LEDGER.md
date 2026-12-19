# Completion Control Ledger

**Working branch:** `knowledge/import-maqam-daw-source`  
**Pull request:** #1 (draft, open, unmerged)  
**Baseline branch head reviewed:** `8c11c028847b4fb3539e6b73574d264795e77ba1`  
**Purpose:** One authoritative checklist for closing the remaining engineering, data, musical-review, interoperability, and release gaps. This ledger supplements the architecture and execution roadmap; it does not override accepted decisions.

## Operating rules

1. A discussion, source field, parser, schema, or passing structural test is not proof of musical correctness.
2. Preserve the original MAQAM DAW archive byte-for-byte. Derived records retain source locators, provenance, license evidence, confidence, review status, and unresolved source fields.
3. Do not infer missing notes, chord qualities, durations, maqam degrees, rhythm strokes, instrument mappings, or section lengths.
4. Production lookup remains closed unless a record is structurally valid, traceable, appropriately licensed, and reviewed by a qualified musical reviewer.
5. Keep the legacy `generate` path unchanged unless a separately reviewed migration explicitly authorizes a change.
6. Microtonal polyphony must fail closed until per-note pitch control is isolated and tested. Never flatten cents to semitones silently.
7. Never mark a phase complete from unit tests alone. Required evidence includes source audit, tests, generated artifact inspection, musical review, and target-DAW audition where applicable.
8. Do not merge PR #1 without the repository owner's explicit approval.

## Verified baseline

- Original knowledge archive: 48 files (45 YAML, 2 Python utilities, 1 Markdown), preserved unchanged in the branch.
- Source inventory: 206 genre cards, 157 rhythm records, 36 maqam/scale records, 24 chord definitions, 33 progression definitions, 20 taxonomy families and 260 taxonomy leaves.
- Import/index inventory: 411 parent/source records plus 57 nested harmony children = 468 envelopes.
- Taxonomy coverage: 206 leaves covered by cards; 54 uncovered.
- Weighted genre references: 2,014 total; 1,964 resolve to research-only records; 50 remain unresolved.
- All 468 envelopes are research-only; production-eligible source count is zero.
- Existing engineering: lossless importer/adapters, review-gated knowledge index, source-family audits, harmony/bass/rhythm contracts and compilers, and opt-in four-track `render-plan` CLI/API.
- Verified Python/MIDI workflow run `50420329221`: success, 144 tests, example MIDI generated and MIDI header verified.
- Source archive audit run `50420212328`: success on the code state preceding the final docs-only updates.
- No CI run is recorded for baseline HEAD `8c11c028847b4fb3539e6b73574d264795e77ba1` itself.
- No FL Studio or Cubase listening/audition has been performed.
- The baseline `render-plan` requires explicit reviewed definitions; it does not translate the original source archive automatically.

## Workstream completion ledger

Statuses mean: **implemented** = code exists; **verified** = relevant automated tests passed; **review-blocked** = external source/expert evidence is required; **not started** = implementation work remains. A mixed status is intentional.

| ID | Workstream | Current state | Remaining closure criteria |
|---|---|---|---|
| C01 | Repository and ingestion | Implemented; verified on prior commits | Re-run both CI workflows on current HEAD; keep archive integrity and 468-record counts stable. |
| C02 | Chord vocabulary | Compiler exists; 24 source candidates research-only | Inspect all source names/intervals/voicings and source context; verify interval meaning; create canonical typed definitions only where explicit; add aliases/qualities as separate types; expert review and license evidence; reviewed fixtures and DAW audition. |
| C03 | Progression vocabulary | 33 source profiles retained; 181 tokens unresolved | Resolve formula grammar, tonal/maqam context, degree quality, extensions, repeats, source `bars` units and exact duration semantics; no pitch/duration inference without evidence; implement typed formula evaluator and fixtures after review. |
| C04 | Harmony/bass interaction | Explicit independent compilers; bass roots must be supplied | Add reviewed harmonic constraints, bass role/voice-leading rules, inversion/voicing constraints and progression-aware bass fixtures; do not derive roots from ambiguous symbols. |
| C05 | Microtonal polyphony | Fail-closed behavior implemented | Design MPE/per-note channel allocation, pitch-bend range and reset isolation; test simultaneous notes, channel exhaustion, overlapping voices, receiver compatibility, and fallback refusal. |
| C06 | Rhythm corpus | 157 profiles preserved; source notation unresolved | Obtain notation key; define separate skeleton/fill/lane grammars; validate `triplet12`, `12`, `free`, lane-specific pitched/percussion syntax; create reviewed named-iqa fixtures and MIDI mapping. |
| C07 | Maqam corpus | 36 profiles audited; source semantics incomplete | Establish regional/school tuning variants, tonic conventions, jins intervals and degree numbering, sayr, ghammāz, cadences, transitions and ornaments from traceable references; expert-review each variant. |
| C08 | Melody expressiveness | Generic phrase contour exists | Implement phrase grammar driven by reviewed maqam paths, phrase boundaries, ornament definitions, articulation, register and cadence; evaluate against sourced examples and human review. |
| C09 | Genre arrangement compiler | 206 cards preserved; no rule execution | Build typed rule/condition model and review-gated compiler; handle absent bars and six section-key mismatches explicitly; define conflict resolution, density, instrumentation, transitions and explainable output. |
| C10 | Instrument ontology | Source roles/IDs preserved but provisional | Canonical instrument/family/role/technique/alias registry; mapping to MIDI programs, sample libraries and user-installed instruments with provenance and license boundaries. |
| C11 | Taxonomy/reference graph | 54 uncovered leaves; 50 unresolved links | Research each item; classify alias vs inline descriptor vs missing concept; record evidence and reviewer decision; no fabricated placeholder records. |
| C12 | Style intelligence | Not started | Typed style traits, weighted constraints, blend compatibility, conflict detection, explainable ranking and deterministic fallback; fixtures across contrasting style pairs. |
| C13 | AI proposal/ranking | Not started | Define tasks and evaluation first; select local/optional model adapters only after model/dataset license and privacy review; benchmark against deterministic baseline; expose confidence and editable suggestions. |
| C14 | Event model and round-trip | Core event contracts exist | Complete rests, ties, articulation, ornaments, phrase metadata, controller/per-note pitch data, serialization round-trip and version migration tests. |
| C15 | API and project lifecycle | Local API foundation exists | Persistent project format, job lifecycle, validation errors, cancellation, resource limits, offline operation and safe file handling. |
| C16 | Editing/preview UI | Not started | Editable timeline/track/section views, chord and rhythm editing, audition controls, warnings/provenance display, undo/redo and project save/load. |
| C17 | DAW interchange | Type 1 MIDI export exists | Verify import and playback in FL Studio and Cubase; test tempo/meter, four tracks, note lengths, pitch bend, instrument assignment; add MPE and other formats only with acceptance fixtures. |
| C18 | Quality/release | Not started | Golden MIDI and JSON fixtures, property/regression tests, listening rubric, performance/resource benchmarks, packaging, clean-machine install test, documentation and release checklist. |

## Dependency order

1. **Source semantics first:** C02, C03, C06, C07, C10, C11. Engineering may build parsers and validators around explicit contracts, but must not fabricate missing musical meaning.
2. **Execution second:** C04, C05, C08, C09, C14. Use reviewed records and keep unsafe output blocked.
3. **Product intelligence third:** C12 and C13. Benchmark against deterministic behavior; AI must not bypass review gates.
4. **Product workflow fourth:** C15 and C16.
5. **Interoperability and release last:** C17 and C18, with earlier smoke tests allowed but no release claim before full acceptance.

## External inputs that cannot be manufactured by code

These are hard evidence dependencies, not excuses to silently skip work:

- The source author's notation key and clarification of ambiguous source fields.
- Qualified Arabic/maqam/rhythm/harmony reviewers for regional variants and musical validity.
- Traceable primary references and license/redistribution evidence for every promoted dataset.
- A human operator to open the generated project in FL Studio/Cubase and audition it with suitable instruments; automated CI cannot truthfully claim this listening test.
- Actual installed instrument/library inventory for reliable sound assignment.

When an external input is unavailable, continue all independent engineering, add fixtures using clearly labelled synthetic test data, and leave the affected source records research-only. Never mark the dependent musical feature complete.

## Definition of done

A workstream can be closed only when all applicable items are true:

- Its input/output contract and architecture are documented.
- Source mapping is lossless and all unresolved fields are visible.
- Validators reject malformed, ambiguous, unreviewed, or unlicensed production records.
- Unit, integration, regression, negative, and round-trip tests pass.
- Generated MIDI/event output is inspected for timing, pitch, duration, overlaps and track correctness.
- Musical fixtures are reviewed by a qualified person where musical semantics are involved.
- Target-DAW audition passes where playback/interoperability is claimed.
- The master roadmap, implementation status, acceptance tests, and this ledger agree.
- CI is green on the exact commit being described as verified.

## Next execution sequence

1. Reconcile the source harmony field audit with the actual 24 chord records and 33 progression records; create an exact per-record report with raw values, candidate interpretation, unresolved fields and review gate.
2. Add a source-to-canonical chord mapping contract and tests that prove lossless retention; do not promote ambiguous arrays.
3. Build a typed progression grammar specification from observed source forms; keep every token unresolved until context is supplied.
4. Add maqam-aware harmony constraints as a separate layer from generic chord spelling; test microtonal refusal and MPE design independently.
5. Continue through C06–C18 in dependency order, updating this ledger and the roadmap after each verified slice.

## Current truth

This project has a substantial working foundation and a tested four-track arrangement compiler. It is **not yet a complete autonomous music arranger**. The most important remaining blockers are source semantics and expert review, executable genre/rhythm/maqam libraries, microtonal polyphony, style/AI intelligence, editable project UI, DAW audition, and release validation.


## C19 — Full composition orchestration architecture

**Status:** Architecture source preserved and reviewed; orchestration contracts, source binding, deterministic stage runner and explicit genre structure slice implemented. Full musical orchestration remains in progress.

- Source: `engine-architecture.yaml` v0.2, embedded in the preserved knowledge archive; standalone upload was confirmed byte-for-byte identical to the embedded YAML.
- Review: [ENGINE_ARCHITECTURE_INTEGRATION.md](ENGINE_ARCHITECTURE_INTEGRATION.md).
- Scope: SongBrief/intent parsing; section × role source maps; blend resolution; shared clock; structure and tonal planning; harmony/rhythm/melody generators; arranger; performance and humanizer; production; renderer; explainability; evaluation; locks and remix state.
- Current code reuse: knowledge index, weighted genre references, source profiles, explicit harmony/bass/rhythm contracts, arrangement-plan compiler, deterministic seed foundations and MIDI export.
- Remaining: canonical contracts, source-map resolver, field-specific clock, typed stage interfaces, conflict semantics, stage diagnostics, immutable state/version tree, scoped reroll and lock behavior, explain report and golden-song evaluation.

### Mandatory architecture decisions before implementation

1. One canonical SourceMap schema for default, per-section and per-role entries.
2. Separate `influence_strength` from normalized `mixture_weight`.
3. Reconcile the two conflicting meanings of `strictness` in the source.
4. Define precedence independently for tempo, meter, tonic, scale/tuning and swing.
5. Define behavior when role-specific sources request incompatible tonal material.
6. Specify polymeter, free-time, triplet/grid conversion and section-boundary timing exactly.
7. Specify referenced but undefined structures: identity_core, flexible, conflicts, taxonomy.influences and conditionals.

No source example or walkthrough is production data. AI proposals remain advisory; hard validators and user locks remain authoritative.


### C19 progress update — first contract/resolver slice

**Implemented in code; CI pending.**
- `src/maqam_stream/orchestration.py`: versioned immutable contracts for SongBrief, SourceMap, SongState, StageResult, diagnostics and hard/soft constraints.
- Canonical source map: role defaults plus explicit whole-cell section/role overrides.
- Independent `influence_strength` and normalized `mixture_weight`.
- Deterministic per-cell resolution and complete brief-grid coverage validation.
- Field-specific master-clock precedence, user locks and visible conflict diagnostics.
- Basic tempo/meter/swing transport validation.
- Tests added in `tests/test_orchestration.py`.

**Still open:** define strictness behavior; production eligibility gate for source records; tonic/tuning domain validation; immutable nested payload enforcement; JSON serialization contract; integration with actual genre knowledge records; stage orchestration; explain report; state history and scoped reroll.

- Clock proposals now distinguish hard from soft: hard proposals override soft precedence; conflicting hard proposals are rejected.
- Nested mapping deep-freeze and canonical serialization remain open; frozen dataclasses alone do not guarantee deep immutability.


### C19 progress update — contract hardening, stage runner and structure slice

**Implemented in code; current-head CI is pending.**

- Deep immutability: nested mappings/lists are frozen for constraints, source maps, clock proposals/decisions and stage payloads.
- Strict brief parsing: seeds must be true integers; booleans/floats/strings are rejected rather than coerced.
- Source binding: each selected genre ID resolves through KnowledgeIndex to a concrete envelope ID. Caller-provided approval labels cannot bypass the index's review/provenance/license gate.
- Deterministic stage runner: pipeline.py derives repeatable per-stage seeds, executes pure transforms, validates JSON-compatible output before committing a child state, records lineage and supports immutable scope locks/unlocks.
- Explainability: explain_state emits a stable machine-readable report containing state lineage, seeds, payloads, diagnostics and locks.
- Genre structure: structure.py compiles only explicit source section names and positive bar counts. Missing durations fail closed; explicit user overrides are recorded separately. Density curves, conditionals and free-form arrangement rules remain non-executable source data.
- New tests: tests/test_pipeline.py, tests/test_structure.py, and expanded orchestration tests.

**Acceptance still open:** current-head CI, actual archive version diff/import, production review of source cards, reviewed density semantics, tonic/tuning domain model, chord/progression source interpretation, rhythm glyph grammar, maqam regional/jins/sayr/cadence semantics, MPE, musical stage implementations, DAW audition and golden-song evaluation.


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


## Knowledge archive v2 import and provenance pipeline

Added a safe ZIP knowledge loader that reads supported members without extracting them, rejects traversal/symlink entries, preserves archive-relative member paths, records the archive SHA-256 and each member SHA-256, and reports duplicate stable IDs. `KnowledgeIndex.from_archive(path)` now builds the review-gated index directly from a ZIP; adapted records retain source-member hashes. The Quickstart documents the direct path.

The v2 archive has 53 members (5 added, 5 changed, 43 unchanged, 0 removed). Its extracted source validator passed with 260 genre cards, 182 rhythms, 44 maqam/scale records, 24 chords and 35 progressions; taxonomy coverage is 260/260. The v2 binary is not yet in Git, but its archive/member manifest and file-level audits are committed under `knowledge/source/` and `docs/`.

The graph audit found six unresolved rhythm IDs, fourteen unique progression labels (26 references), and two chord vocabulary labels (18 references). These remain unresolved and production-blocking; no aliases or musical interpretations were inferred. See `docs/KNOWLEDGE_V2_REFERENCE_AUDIT.md`.

## Latest verified CI checkpoint

Branch HEAD `89f63a149ed773ba87429694d5ee3bb74634ad70`: 328 unit tests passed; example MIDI generation and MIDI Type 1 header verification passed; the repository source-archive validation workflow passed. This validates the current committed code and the older committed archive, not the uncommitted v2 ZIP binary or its musical correctness.


## Rhythm lane inventory and review preparation

The v2 rhythm source contains 132 distinct lane labels across 189 source-file/lane pairs and 148 patterns with lane maps. Added `collect_lane_review_inventory` and `tools/export_lane_review_template.py`. The inventory identity includes the source path so the same lane label in different libraries is not silently merged. The generated TSV records pattern IDs and observed raw symbols, leaves canonical role/provenance/confidence blank, and defaults every row to `research_only`. The existing exact-match lane-role resolver requires explicit review state, provenance and confidence; it does not infer roles from lane names.

A review template generated from the attached v2 archive is available as a separate TSV deliverable. No lane mapping has been approved, and rhythm glyphs remain uninterpreted for MIDI rendering.
