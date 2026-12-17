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

## 4. Rhythm Engine
**Module:** `maqam_stream.rhythm`.  
**Input:** bar start tick, meter numerator/denominator, section energy, PPQ.  
**Output:** immutable drum-hit events with absolute tick, General MIDI drum note, velocity and duration.  
**Current starter rule:** kick on the bar start; a snare anchor at the middle beat for meters with at least three denominator-note beats; closed hi-hat on every beat; additional offbeat hats at energy >= 0.6. Beat duration is derived from the denominator, not assumed to be a quarter note.  
**Limitations:** generic starter groove only. It does not claim to represent named iqa'at, regional performance practice, swing, fills, or expert-validated accents.

## 5. Melody Engine
Generates monophonic phrases from scale degrees and contour constraints. Internal pitch is cents. First slice demonstrates maqam-scale notes and pitch-bend export; advanced sayr, ajnas, ghammāz, cadences, and ornaments remain future work. The new record validator prepares the data contract but is not yet consumed by the generator.

## 6. Bass and Harmony Engines
Generate role-aware accompaniment while respecting tonal and section constraints. First slice uses conservative scale-tone accompaniment; advanced maqam harmony requires expert-reviewed rules.

## 7. Arrangement Engine
Maps sections to energy/density/role changes. First slice creates section-aware variations using the energy value.

## 8. MIDI Exporter
Writes Standard MIDI File Type 1 with tempo, time signature, track names, note events, and pitch bends. The initial implementation supports a monophonic microtonal lead track and equal-tempered accompaniment.

## 9. Validation and QA
Checks event ranges, durations, note overlaps where unsupported, MIDI structure, and deterministic output. Later stages add music-theory and human evaluation.

## 10. Optional AI Proposal Engine
A model may propose melodies, rhythms, or arrangement candidates. It must return the same event/brief contracts, expose model/version/license, and pass deterministic validators. If unavailable, the deterministic engine remains functional.
