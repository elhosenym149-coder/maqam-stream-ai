# Engine Specifications

## 1. Brief Parser
**Input:** JSON musical brief.  
**Output:** validated immutable intent object.  
**Rules:** reject invalid tempo, meter, root, section lengths, unknown role IDs, and invalid energy values.

## 2. Knowledge Resolver
**Input:** maqam/style/rhythm IDs.  
**Output:** intervals, traits, patterns, references, confidence, and warnings.  
**Initial state:** small hand-reviewed maqam seed; no claim that it represents a complete Arabic music theory corpus.

## 3. Maqam Knowledge Record Contract
**Module:** `maqam_stream.maqam_schema`.  
**Validator:** `validate_maqam_record(record)` validates a versioned record and returns a defensive copy.  
**Required domains:** tuning variants (ordered cents intervals), ajnas degree memberships, sayr pathways, optional ghammāz degree, cadence degree paths, ornament identifiers, provenance, confidence and review status.  
**Provenance minimum:** source ID, title, locator and license for every source entry. Confidence is bounded from 0 to 1. Degree references are checked against the tuning variant's degree count.  
**Important boundary:** this is a structural contract, not an authority on Arabic music theory. It does not infer tuning, jins boundaries, sayr, ghammāz, cadences or ornaments. Real records must be populated from inspectable sources and expert review. Regional and performance variants should remain separate records/variants rather than being flattened.

## 4. Rhythm Knowledge Contract and Registry
**Modules:** `maqam_stream.rhythm_schema`, `maqam_stream.rhythm_registry`.  
The versioned record contract captures rhythm ID/names, meter, subdivisions per beat, ordered stroke positions with sound (`dum`, `tak`, `other`, `rest`) and accent, variant labels, optional sourced tempo range, provenance, confidence and review status. The registry validates JSON records, rejects duplicate IDs, and exposes only `reviewed`/`approved` records as production-usable. This is structural validation only; it does not certify an iqa' or populate any named rhythm.

## 5. Rhythm Engine
**Module:** `maqam_stream.rhythm`.  
**Input:** bar start tick, meter numerator/denominator, section energy, PPQ.  
**Output:** immutable drum-hit events with absolute tick, General MIDI drum note, velocity and duration.  
**Current starter rule:** kick on the bar start; a snare anchor at the middle beat for meters with at least three denominator-note beats; closed hi-hat on every beat; additional offbeat hats at energy >= 0.6. Beat duration is derived from the denominator, not assumed to be a quarter note.  
**Limitations:** generic starter groove only. It does not claim to represent named iqa'at, regional performance practice, swing, fills, or expert-validated accents.

## 6. Melody Engine
**Module:** `maqam_stream.melody`.  
**Current phrase layer:** `build_section_phrases` creates deterministic two-bar phrase units with a broad arc (stability, exploration, rise, return to tonic), energy-scaled movement density, seeded variation and phrase anchors. The MIDI generator now consumes these phrase events for the monophonic lead.  
**Boundary:** this is a generic contour grammar, not source-backed maqam sayr, jins behavior, ghammāz handling, cadence grammar or ornament interpretation. It must not be described as expert maqam phrasing. The maqam record schema/registry is not yet connected to this engine.

## 7. Harmony and Bass Engines

## Harmony registry

`maqam_stream.harmony_registry.load_harmony_records(path)` loads JSON chord/progression definitions, validates each against the explicit schema, retains structurally valid research-only records, and exposes separate production-eligible tuples. Duplicate IDs are rejected deterministically. This registry does not ingest the source YAML directly or promote source records automatically.
**Harmony modules:** `maqam_stream.harmony_schema`, `maqam_stream.harmony`. The schema validates explicit interval-cents chord definitions and progressions made from stable chord IDs. The compiler creates deterministic absolute pitch-cents events, supports inversion, and sequences explicit quarter-note durations. Both progression and referenced chords must be reviewed/approved with structured provenance. MIDI rendering accepts only semitone-aligned chord tones; microtonal polyphony is refused until per-note channel/MPE support exists. No Roman-numeral parsing or chord-quality inference is performed.

**Bass:** an explicit opt-in bass pattern compiler is implemented and is connected by the integrated arrangement-plan compiler. The legacy `generate` path still uses its tonic scaffold. Automatic bass voice-leading and source-pattern translation are not implemented. Advanced maqam harmony requires expert-reviewed rules.

## 8. Arrangement Engine
Maps sections to energy/density/role changes. First slice creates section-aware variations using the energy value.

## 9. MIDI Exporter
Writes Standard MIDI File Type 1 with tempo, time signature, track names, note events, and pitch bends. The initial implementation supports a monophonic microtonal lead track and equal-tempered accompaniment. The harmony renderer rejects microtonal chord tones rather than applying a shared bend to simultaneous notes.

## 10. Validation and QA
Checks event ranges, durations, note overlaps where unsupported, MIDI structure, and deterministic output. Later stages add music-theory and human evaluation.

## 11. Optional AI Proposal Engine
A model may propose melodies, rhythms, or arrangement candidates. It must return the same event/brief contracts, expose model/version/license, and pass deterministic validators. If unavailable, the deterministic engine remains functional.


## Bass engine (implemented opt-in slice)

The bass engine compiles reviewed monophonic patterns whose events specify quarter-note start/duration, cents offset from an explicit root, and velocity. Progression steps bind an explicit `bass_root_midi` and `bass_pattern_id`. Pattern/progression provenance and review gates are mandatory. The MIDI renderer rejects microtonal notes until pitch-bend/MPE handling is available. This engine is not yet wired into the default generator.


## 8.1 Integrated reviewed arrangement compiler

**Module:** `maqam_stream.arrangement`; CLI: `maqam-stream render-plan`.

The compiler validates a single arrangement plan and embedded reviewed records, then coordinates:
- A selected maqam tuning variant for absolute-cent melody pitch.
- Optional source-backed Sayr paths, cadence endpoints, and explicit jins-segment degree constraints.
- Explicit chord definitions and harmony progressions with exact section-duration matching.
- Explicit bass progression roots and named reviewed bass patterns.
- A reviewed rhythmic-cycle grid, meter/subdivision validation, variant selection, and caller-supplied sound-to-MIDI mapping.
- Four editable MIDI role tracks with fail-closed microtonal harmony/bass behavior.

No progression symbols, source rhythm glyphs, chord names, bass roots, or melody degrees are guessed. The original `generate` path remains unchanged. Current limitation: harmony/bass progression step durations use whole quarter notes; section lengths must therefore resolve to whole quarter-note counts.
