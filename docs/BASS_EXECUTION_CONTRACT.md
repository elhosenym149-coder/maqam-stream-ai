# Bass Execution Contract

Status: explicit pattern compiler implemented as a separate, opt-in engine. The default generator still uses its starter bass scaffold.

## Pattern data

A bass pattern is an ordered, monophonic list of events. Each event states its start and duration in quarter-note units, an integer cents offset from an explicitly supplied root MIDI pitch, and velocity. The pattern declares its length, provenance, confidence, and review status.

## Progression binding

Every bass-enabled progression step must explicitly supply:
- `duration_quarters`
- `bass_root_midi`
- `bass_pattern_id`

The bass engine does not derive a root from a chord name, chord intervals, Roman numeral, maqam degree, or progression position. This allows regional and non-tertian bass behavior to be authored directly and reviewed.

## Validation and MIDI

Patterns must be reviewed/approved and have structured provenance. Events must be time-ordered, fit inside the pattern, remain within pitch bounds, and not overlap. Pattern length cannot exceed its progression step. The renderer currently accepts semitone-aligned notes only and refuses microtonal events until a suitable pitch-bend/MPE strategy is implemented.

## Integration boundary

This is an opt-in compiler API. It does not alter the default generator or automatically convert MAQAM DAW source records. Source bass semantics and named patterns remain research-only until reviewed.
