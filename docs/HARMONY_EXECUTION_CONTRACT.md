# Harmony and Bass Execution Contract

Status: explicit harmony compiler implemented; source harmony records remain research-only until adapted, reviewed, and licensed.

## Chord definition

A chord definition carries a stable ID, name, strictly increasing interval cents from the root, optional inversion index, provenance, confidence, and review status. The engine does not infer a chord from its name. It does not assume equal temperament or Western tertian construction: all voicing tones are explicit cents values.

Inversion rotates the selected lower tones above the octave. The result is a deterministic ordered set of absolute pitch-cents events.

## Progression definition

A progression is an ordered list of explicit chord IDs with integer quarter-note durations and optional velocity. Roman-numeral formulas, shorthand names, and unresolved source strings are not parsed or guessed. Missing chord IDs fail closed.

## MIDI boundary

Compiled events preserve exact absolute cents. The current renderer writes only semitone-aligned chord tones. If any tone is microtonal, rendering refuses rather than flattening cents or sending a shared channel bend that would detune every simultaneous chord tone. Per-note channels/MPE are a later MIDI capability.

## Production gate

Both progression and every referenced chord must be reviewed/approved and have structured provenance. Unreviewed source records remain research-only. The default generator is unchanged until source semantics, voicing rules, and MIDI channel allocation are reviewed and tested.

## Not yet implemented

- No conversion of MAQAM DAW chord records into production definitions.
- No Roman-numeral grammar or harmonic-function inference.
- No automatic chord selection from maqam degrees.
- No automatic bass voice-leading or source-pattern translation; an explicit reviewed bass pattern compiler is available through the integrated arrangement-plan path.
- No polyphonic microtonal chord export (MPE/channel allocator required).


## MAQAM DAW source mapping audit

The original `harmony.yaml` contains 24 keyed chord records with `name` (Arabic/English) and `semitones` arrays. These arrays are exposed as candidate cents intervals in the source profile only when they are strictly increasing integer semitone values beginning at zero. This is a candidate representation, not an approved executable chord: source provenance/license and expert review are still absent.

The 33 progression records contain `name`, `bars` arrays of Roman-numeral-like symbols, and optional `notes`, `todo`, and `verify` fields. The source adapter now tokenizes accidental, Roman degree, raw suffix, and an explicit trailing repeat marker such as `x8`. It preserves each source unit and never assigns chord pitches, durations, harmonic function, or MIDI events. Symbols remain `symbolic_unresolved` until a reviewed grammar and musical context exist.
