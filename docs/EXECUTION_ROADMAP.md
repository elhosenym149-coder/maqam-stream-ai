# Execution Roadmap

This roadmap is the project control document. A phase is not complete merely because files exist; its acceptance tests must pass.

## Current phase status

| Phase | Status | Evidence / remaining gate |
|---|---|---|
| 0. Repository foundation | Implemented; verification pending | Charter, architecture, contract, decision log, research and CI workflow are committed. No workflow run is visible through the connected GitHub interface yet. |
| 1. First vertical slice | Code implemented; not yet verified | CLI, deterministic multi-track MIDI generator, local HTTP API and tests are committed. Must pass CI and be auditioned in a DAW. |
| 2. Knowledge ingestion | Generic importer implemented; source-specific adapter pending | JSON/YAML importer preserves source records and provenance. Actual MAQAM DAW Knowledge archive must be inspected before mapping its schema. |
| 3. Musical event contract | Draft v0.1 | Cents and ticks are specified; implementation needs richer event types and round-trip tests. |
| 4. Rhythm engine | Not started beyond basic 4/4-style scaffold | Meter-aware patterns, subdivisions, groove, swing and named rhythmic cycles are required. |
| 5. Maqam and melody engine | Prototype only | Starter scale approximations exist; ajnas, sayr, ghammāz, cadences, tuning variants and ornaments require expert-reviewed rules. |
| 6. Harmony and bass | Prototype only | Current accompaniment is a scaffold, not validated maqam harmony. |
| 7. Arrangement engine | Prototype only | Section energy changes are present; instrument roles, transitions, density and call/response remain. |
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
| 4. Rhythm engine | Meter-aware rhythmic patterns, subdivisions, groove, swing | Pattern library tests across meters |
| 5. Maqam and melody engine | Ajnas, sayr, ghammāz, cadences, melodic contour, ornament rules | Expert-reviewed maqam test suite |
| 6. Harmony and bass | Chord vocabulary, bass roles, maqam-aware harmonic constraints | No unsupported Western-chord assumptions |
| 7. Arrangement engine | Section maps, role allocation, density/energy curves, transitions | Full arrangement fixture passes structural and musical checks |
| 8. Style intelligence | Genre traits, blend compatibility, weighted constraints | Explainable style blend and conflict report |
| 9. AI proposal layer | Optional local model adapters and ranking | Model license, dataset provenance, benchmark and fallback verified |
| 10. API and user interface | Local API, job manager, editor/preview UI | Offline workflow and project persistence |
| 11. DAW interchange | MIDI improvements, MusicXML, DAW-specific templates | Import/export tests in target DAWs |
| 12. Quality and release | Golden fixtures, listening evaluation, packaging | Release checklist signed off |

## Immediate next work

1. Obtain and audit the actual MAQAM DAW Knowledge source archive.
2. Run the committed CI workflow; fix any build or test failures.
3. Replace the starter maqam seed with versioned tuning-aware knowledge records.
4. Build rhythmic-pattern representation and a dedicated rhythm engine.
5. Upgrade melody generation to maqam-aware phrase construction (not scale-note roulette).
6. Add MPE/channel-per-note MIDI export and test quarter tones in target instruments.
7. Add role-aware arrangement planning and style compatibility.
8. Define an evaluation benchmark before integrating any generative model.

## Stop conditions

Do not advance if:
- A generated MIDI file is structurally invalid.
- The output ignores the selected meter or maqam constraints.
- Microtonal pitch information is silently discarded.
- A dependency's code/model/dataset license is unclear.
- A feature is only a UI placeholder but presented as complete.
- A migration could damage or overwrite user knowledge data.
