# Engine v0.2 implementation matrix

This matrix separates implemented code from design-only or research-only behavior. A module existing does not mean the full architecture stage is complete.

| Architecture stage | Current implementation | Remaining work / boundary |
|---|---|---|
| M1 Intent parser | Strict structured candidate payload parser; expanded SongBrief with style weights, mood, tempo, tonic, maqam, vocal, lyrics and references | Natural-language extraction is supplied by the calling model; no local NLP parser or automatic follow-up question generator |
| M2 Blend resolver | Per-section/per-role SourceMap; normalized mixture weights; separate influence strength; reviewed compatibility rules; source binding and role-profile extraction | Full identity-core/flexible-field merge rules and automatic technique/production blending |
| M3 Structure planner | Explicit section plans, density curves, validation and explicit extend/cut/reorder operations | Automatic form generation and source-conditioned section sampling |
| M4 Tonal planner | Source scale adapter, exact cents pitch tables, requested maqam knowledge gate, tonic/tempo clock locks | Maqam sayr, ajnas/jins transitions, ghammāz/cadence grammar, tuning-system resolver and automatic key compatibility |
| M5 Harmony | Explicit chord definitions/progressions, inversion and timing compiler; MPE channel renderer exists separately | Roman-numeral parsing, inferred chord quality, source progression normalization and MPE-aware harmonic compilation |
| M6 Rhythm | Meter-aware explicit rhythm events and subdivisions; source glyphs preserved | Raw source glyph alphabet still has unresolved semantics; no automatic glyph-to-MIDI translation or source-pattern validation promotion |
| M7 Melody | Seeded generic contour generator connected to scale cents and instrument validation | Reviewed maqam sayr/jins grammar, ornament library, melodic cadence and lyric prosody |
| M8 Arranger | Role-to-card mapping; core/common/optional selection; explicit probability overrides and conditional rules | Physical instrument/library patch mapping; duplicate style-source identity merge rules |
| M9 Performance | Instrument range/technique validation, articulation events, MPE zones and note-level pitch bend rendering | Broader instrument-specific performance grammars and DAW audition across instrument libraries |
| M10 Humanizer | Existing deterministic humanization primitives | Style-specific calibrated humanization profiles and broader source-backed timing/velocity distributions |
| M11 Production | Mix/production source fields are preserved for research and role extraction | Actual DSP chain, gain staging, EQ/compression/reverb execution, loudness and audio-stem rendering |
| M12 Renderer | Editable MIDI Type 1 render-plan output; MPE track helper; portable JSON project/session persistence | Full MPE integration through every harmony/arrangement path, audio stems and DAW-native project export |

## Cross-cutting implementation

- SongBrief, SourceMap, SongState, MasterClock and StageResult contracts.
- Deterministic weighted probability with conditional traces and hard eligibility.
- Exact source-envelope binding and research/production separation.
- ZIP knowledge intake via `load_knowledge_archive` and `KnowledgeIndex.from_archive`; archive/member SHA-256 provenance is retained through adapted records, while unresolved references and research-only records remain gated.
- Exact-match lane-role registry with review/provenance/confidence gates; source-context-preserving lane inventory export is implemented, but no v2 lane is approved or auto-mapped yet.
- Section-aware meter resolution, tempo half/double-time, rational grid mapping, swing ownership and tonic transposition helpers.
- Deterministic stage runner, reroll index, branch-aware undo/redo, checkout and remix operations.
- Portable project JSON save/load; every saved branch is revalidated against the current knowledge index on restore.
- CI validates Python tests and the committed source archive. The newer attached v2 ZIP was structurally audited separately; its binary archive is not yet stored in this repository. The exact standalone engine architecture v0.2 YAML is stored at knowledge/source/engine-architecture-v0.2.yaml.

## Release gate

Do not mark the engine production-ready until:
1. the new source archive is versioned into the repository and all file-level diffs are reconciled;
2. research-only cards, scales, rhythms and progressions have explicit review decisions and provenance;
3. source-backed harmony/rhythm/maqam/melody generation is integrated end-to-end;
4. the MPE path is wired through the complete arranger and MIDI renderer;
5. production audio processing and stems are implemented or explicitly delegated to a DAW;
6. integration tests are auditioned in FL Studio and Cubase.


### Session-to-MIDI render bridge

Added session_renderer.py. It checks the arrangement plan against the active SongBrief and MasterClock (title, section order, exact/ranged tempo, tonic when numeric, maqam ID, global/section meter support), blocks research-mode sessions, and runs the existing reviewed-record MIDI compiler as a recorded renderer stage. The current arrangement compiler has one global meter; section-specific meter changes are explicitly rejected until renderer support exists.


## v2 source graph audit (2026-12-19)

The new attached v2 archive contains 260 genre cards, 182 rhythm patterns, 44 maqam/scale records, 24 chord definitions and 35 progressions. Structural validation passes, but source-link resolution is not complete. The exact reference audit is recorded in [KNOWLEDGE_V2_REFERENCE_AUDIT.md](KNOWLEDGE_V2_REFERENCE_AUDIT.md).

- 556 rhythm references and 1,072 maqam/scale references were enumerated from genre cards.
- Six rhythm references are unresolved: `nubian_clap`, `trap_basic`, `boom_bap_basic`, `rock_basic`, and `nu_jazz_break` (with `boom_bap_basic` used twice).
- Fourteen unique progression labels (26 references) do not exactly match the progression registry. No Roman-numeral or name-based inference is permitted.
- Two chord-vocabulary labels (`major`, `minor`; 18 references) do not exactly match registry IDs. No automatic aliasing is approved.
- These links remain blocked for production until explicit reviewed mappings or source definitions exist.
- The v2 binary ZIP is still not committed: the current GitHub write interface accepts text/blob content but cannot read the local attachment path. Its exact hash and file-by-file delta are preserved in the source archive audit; do not claim the binary is versioned in Git.


## Knowledge archive v2 intake (2026-12-19)

The attached v2 source snapshot was compared file-by-file against the prior archive. It contains 53 files: 5 added, 5 changed, 43 unchanged, and no removals. Its source validator passes with 260 genre cards, 44 maqam/scale records, 182 rhythm patterns, 24 chords, and 35 progressions; taxonomy coverage is 260/260.

A separate import-readiness audit found 165 cards marked `verify` and 118 marked `todo` (flags may coexist). The rhythm libraries expose 132 distinct lane names, so role/lane normalization is a required adapter stage; no automatic glyph-to-MIDI conversion is permitted. The current alphabet observed across rhythm patterns includes symbols not covered by the older documented set, so symbol semantics must be versioned per library before rendering.

The archive hash and per-file change manifest are recorded at `knowledge/source/maqam-daw-knowledge-v2.manifest.json`; detailed diff at `docs/KNOWLEDGE_V2_DIFF_AUDIT.md`. The binary ZIP itself is not yet committed. All imported v2 records remain research-only until reviewed with structured provenance and engine-safe semantic validation.
