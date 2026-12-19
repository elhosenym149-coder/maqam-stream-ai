# Execution Roadmap

This roadmap is the project control document. A phase is not complete merely because files exist; its acceptance tests must pass.

## Current phase status

| Phase | Status | Evidence / remaining gate |
|---|---|---|
| 0. Repository foundation | Implemented; verification pending | Charter, architecture, contract, decision log, research and CI workflow are committed. |
| 1. First vertical slice | Code implemented; verification and DAW audition pending | CLI, deterministic multi-track MIDI generator, local HTTP API and tests are committed. |
| 2. Knowledge ingestion | Source archive and lossless source-family adapters implemented; final classification CI pending | 411 source items retained; 4 expected structural no-ID warnings remain; category mapping is being verified against the full archive. |
| 3. Musical event contract | Draft v0.1 | Cents and ticks are specified; richer event types and round-trip tests remain. |
| 4. Rhythm engine | Generic starter plus guarded raw-skeleton parser and reviewed-event compiler contract implemented | 157 source rhythm records remain research-only; source symbols are preserved without semantic mapping; reviewed normalized records can compile through a separate gate. |
| 5. Maqam knowledge and melody | Record validator/registry and generic phrase contour implemented; source adaptation pending | 36 source maqam/scale entries are available but regional tuning/provenance and expert review remain. |
| 6. Harmony and bass | Explicit harmony compiler and opt-in reviewed bass-pattern compiler implemented; source integration pending | Explicit cents intervals, inversions and deterministic progression sequencing work. Source 24 chords/33 progressions remain research-only; Roman-numeral parsing and polyphonic microtonal MIDI are not implemented. |
| 7. Arrangement engine | Prototype only | Genre cards contain arrangement and instrument-role material; adapter and executable arrangement rules remain. |
| 8. Style intelligence | Not started | Genre traits, blend compatibility and explainable conflict resolution remain. |
| 9. AI proposal layer | Not started | Select model only after a measurable task, licensed data, benchmark and local fallback are defined. |
| 10. API and user interface | API foundation implemented | Local HTTP endpoints exist; persistent projects, job queue and UI remain. |
| 11. DAW interchange | Basic MIDI Type 1 export | Test in target DAWs; add MPE/channel allocation, MusicXML and project interchange. |
| 12. Quality and release | Not started | Golden fixtures, listening evaluation, packaging and release checklist remain. |

## Full delivery roadmap

| Phase | Deliverable | Exit gate |
|---|---|---|
| 0. Repository foundation | Charter, architecture, data contract, decisions, CI/test baseline | Docs agree; tests run cleanly |
| 1. First vertical slice | Brief validation → maqam lookup → multi-track MIDI | Example MIDI opens in a DAW; deterministic tests pass |
| 2. Knowledge ingestion | Versioned YAML/JSON knowledge packs and validation reports | Import a real MAQAM knowledge pack without data loss |
| 3. Musical event contract | Notes, rests, ornaments, rhythmic events, cents, provenance | Round-trip JSON tests and microtonal tests |
| 4. Rhythm engine | Meter-aware rhythmic patterns, subdivisions, groove, swing | Pattern library tests across meters and expert-reviewed named cycles |
| 5. Maqam knowledge and melody | Source-backed tuning, ajnas, sayr, ghammāz, cadences, melodic contour, ornament rules | Expert-reviewed maqam test suite |
| 6. Harmony and bass | Chord vocabulary, bass roles, maqam-aware harmonic constraints | No unsupported Western-chord assumptions |
| 7. Arrangement engine | Section maps, role allocation, density/energy curves, transitions | Full arrangement fixture passes structural and musical checks |
| 8. Style intelligence | Genre traits, blend compatibility, weighted constraints | Explainable style blend and conflict report |
| 9. AI proposal layer | Optional local model adapters and ranking | Model license, dataset provenance, benchmark and fallback verified |
| 10. API and user interface | Local API, job manager, editor/preview UI | Offline workflow and project persistence |
| 11. DAW interchange | MIDI improvements, MusicXML, DAW-specific templates | Import/export tests in target DAWs |
| 12. Quality and release | Golden fixtures, listening evaluation, packaging | Release checklist signed off |

## Immediate next work

1. Connect the review-gated knowledge index to the engine resolver and phrase generator; production lookups must remain blocked until records pass expert review and provenance/license checks.
2. Validate normalized source profiles and build executable renderers only after review: genre constraints, rhythm stroke grids, maqam tuning/sayr, and harmony voicings.
3. Resolve the 54 taxonomy leaves without corresponding genre cards; retain all existing TODO/verify/reference notes.
4. Populate genuinely sourced maqam records only after tuning/region/source are established.
5. Populate the rhythm registry only from traceable sources; retain regional variants and require review before production use.
6. Guarded rhythm source parser/compiler contract is implemented; next obtain and review the notation key, then add sourced rhythm fixtures before any named-cycle integration. Keep generic groove as fallback.
7. Explicit harmony chord/progression compiler is implemented; next map source definitions only after reviewing fields and voicings, then implement a progression-aware bass role. Preserve cents and add per-note channel/MPE support before polyphonic microtonal rendering.
8. Upgrade generic phrase contour to maqam-aware construction using reviewed ajnas, sayr, ghammāz, cadences and ornaments.
9. Add MPE/channel-per-note MIDI export and test quarter tones in target instruments.
10. Define an evaluation benchmark before integrating any generative model.

## Stop conditions

Do not advance if:
- A generated MIDI file is structurally invalid.
- The output ignores the selected meter or maqam constraints.
- Microtonal pitch information is silently discarded.
- A dependency's code/model/dataset license is unclear.
- A feature is only a UI placeholder but presented as complete.
- A migration could damage or overwrite user knowledge data.


## Bass compiler update

The opt-in bass compiler is implemented in `src/maqam_stream/bass.py`, with its own execution contract and tests. It requires explicit root MIDI pitch and pattern ID on every bass progression step; it does not infer roots or translate source chord labels. The default generator still uses its starter bass scaffold. Source pattern integration and expert review remain pending.


## Harmony source adapter update

Source harmony normalization now has a research-only v1.1 profile. Chord `semitones` arrays can be surfaced as candidate cents intervals after structural validation, without approval. Progression `bars` values are preserved as source units and lexically tokenized; the engine does not infer chord pitches, durations, key, or harmonic function. Next step is to define and test an explicit, reviewable progression grammar against all 33 source records before any executable mapping.


## Integrated arrangement compiler — completed engineering slice

The opt-in `render-plan` path now coordinates reviewed maqam tuning/Sayr/cadence data, explicit harmony progressions, explicit bass patterns/roots, and reviewed rhythm stroke grids into a four-track MIDI file. It has dedicated end-to-end and fail-closed tests. The default `generate` path remains unchanged. Next work after this slice is musical source review, MPE/per-note export, and listening evaluation—not automatic promotion of the MAQAM DAW source archive.
