# Execution Roadmap

This roadmap is the project control document. A phase is not complete merely because files exist; its acceptance tests must pass.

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

## Immediate implementation order

1. Establish the repository's executable baseline.
2. Implement the smallest end-to-end MIDI arrangement that proves the architecture.
3. Add a knowledge-pack schema and import the actual MAQAM DAW Knowledge source.
4. Expand musical correctness before adding a generative model.
5. Add models only where they measurably improve a defined task.

## Stop conditions

Do not advance if:
- A generated MIDI file is structurally invalid.
- The output ignores the selected meter or maqam constraints.
- Microtonal pitch information is silently discarded.
- A dependency's code/model/dataset license is unclear.
- A feature is only a UI placeholder but presented as complete.
- A migration could damage or overwrite user knowledge data.
