# Acceptance Tests

## First vertical slice — authored tests
- Valid JSON brief parses; invalid tempo/meter/section data is rejected.
- Unknown maqam is rejected with an actionable error.
- Each requested role produces a distinct MIDI track.
- MIDI file begins with MThd and contains a valid Type 1 header.
- Tempo and meter metadata are present.
- Lead track contains note-on, note-off, and pitch-bend events.
- Pitch-bend range is explicitly set through MIDI RPN 0,0.
- Pitch-bend reset occurs after each microtonal note.
- Output is deterministic for the same input and seed.
- No cloud/network call is made by the generator.
- Example can be generated using documented commands.

## Knowledge importer — authored tests
- JSON source fields and nested structures are preserved.
- Source path, collection, record index, and recognized IDs are recorded.
- Duplicate stable IDs are reported.
- Unsupported file types are rejected.
- YAML support is tested when the optional PyYAML extra is installed.
- Import never modifies source files.

## Local API — authored integration tests
- `GET /health` returns service status.
- `POST /v1/generate` creates a MIDI file and returns structured metadata.
- `POST /v1/render-plan` rejects invalid plans and renders a valid reviewed four-track arrangement plan.
- Invalid musical briefs return HTTP 400.
- Cross-origin requests are blocked.
- Unsupported content types are rejected.
- Request size is bounded.

## Integrated arrangement compiler — authored tests
- All embedded maqam, harmony, bass, and rhythm records pass explicit review/provenance gates.
- Tuning variant, Sayr step, cadence endpoint, jins segment, and ghammāz landmark references are checked.
- Harmony and bass progression lengths exactly fill each section.
- Rhythm meter, subdivisions, variant selection, sound map, and bar-boundary event lengths are checked.
- Melody remains monophonic; microtonal harmony/bass fail closed.
- Four editable role tracks are written to MIDI.
- CLI and local API render-plan paths are exercised.
- Invalid review status, unknown references, meter/duration mismatch, invalid cadence/jins/ghammāz, and missing drum mappings are rejected.

## Verification status
Python CI passed 141 unit/integration tests on commit `9b65da43851d3069f76f67b261c0533b733c5210`; the source archive validation workflow also passed on that commit. This verifies software structure and deterministic rendering, not musical authenticity, legal rights, or external DAW compatibility. A target-DAW import and listening review are still outstanding.

## Musical review — required before calling this an arrangement engine
- A musician reviews maqam intervals and phrase behavior.
- Rhythm patterns are checked against the named meter and style.
- Bass and harmony do not contradict the chosen tonal constraints.
- The MIDI is imported into at least one target DAW and auditioned with a suitable instrument.
- Quarter-tone behavior is verified with a receiver that supports pitch bend.

## Later phases
Add golden MIDI fixtures, property tests, round-trip import/export, DAW integration checks, human preference evaluation, and model benchmark comparisons.
