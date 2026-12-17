# Rhythm Source and Execution Contract

Status: guarded first contract implemented; source notation semantics remain unresolved.

## Two separate representations
1. Raw source skeleton: exact notation string plus ordered opaque symbols and source offsets. Whitespace is not an event. No symbol is interpreted.
2. Normalized rhythm record: meter, subdivisions per beat, explicit stroke events, accents, variants, provenance, confidence, and review status. A raw token is never silently converted into a normalized stroke.

Raw skeletons report semantic_status=unresolved. Grid validation detects invalid meter/subdivision values and optional token-count mismatches, but does not certify musical meaning.

## Production compilation
compile_reviewed_rhythm accepts only review_status=reviewed or approved and validates the normalized schema first. Positions are integer subdivision slots. Tick positions are calculated exactly as:
tick = position * PPQ * 4 / (meter.denominator * subdivisions_per_beat)

Compilation fails if PPQ cannot represent the subdivision exactly. Default explicit sound mappings are dum -> GM 36 and tak -> GM 38; other requires a caller-supplied note mapping; rest emits no note. Accent velocities are configurable. Duplicate events with the same position and sound are rejected; distinct simultaneous sounds are allowed. Ordering is deterministic.

## Not implemented / expert review required
- No MAQAM DAW source symbol (., B, C, D, K, S, T, X, k, x) is assigned a sound, rest, accent, or timing meaning.
- No source skeleton is compiled directly to MIDI.
- No named iqa' pattern is promoted or connected to the default generator.
- Duration/articulation, swing, ornamentation, regional variants, and sound-library mapping need reviewed definitions.
- The current generator continues using its generic meter-aware starter groove.

Production requires traceable provenance, rights/licensing review, explicit semantics, regional context where relevant, qualified human review, and regression fixtures.
