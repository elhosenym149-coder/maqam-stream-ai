# Rhythm Source and Execution Contract

Status: guarded first contract implemented; source notation semantics remain unresolved.

## Two separate representations

1. Raw source skeleton: exact notation string plus ordered opaque symbols and source offsets. Whitespace is not an event. No symbol is interpreted.
2. Normalized rhythm record: meter, subdivisions per beat, explicit stroke events, accent, optional velocity, duration, articulation, declared variant, provenance, confidence, and review status. A raw token is never silently converted into a normalized stroke.

Raw skeletons report semantic_status=unresolved. Grid validation detects invalid meter/subdivision values and optional token-count mismatches, but does not certify musical meaning.

## Production compilation and rendering

compile_reviewed_rhythm accepts only records with review_status=reviewed or approved and validates the normalized schema first. Positions are integer subdivision slots. The output event carries:
- absolute tick within the cycle;
- rational beat position (Fraction);
- resolved MIDI note and velocity;
- duration in ticks;
- sound label, optional articulation, and optional declared variant.

Tick positions are calculated exactly as:
tick = position * PPQ * 4 / (meter.denominator * subdivisions_per_beat)

Compilation fails if PPQ cannot represent the subdivision exactly. Default explicit sound mappings are dum -> GM 36 and tak -> GM 38; other requires a caller-supplied note mapping; rest emits no note. Accent velocities are configurable and can be overridden per stroke. Duration can be set per stroke or by the caller. Variants must be declared in variant_labels.

render_reviewed_rhythm invokes the gated compiler before adding notes to a MidiTrack-like object. Unreviewed records therefore cannot reach the MIDI track through this renderer.

Duplicate events with the same position and sound are rejected. Different sounds may occur simultaneously. Overlapping note-on intervals for the same MIDI note are rejected; different MIDI notes may overlap. Event ordering is deterministic by tick, note, and sound.

## Not implemented / expert review required

- No MAQAM DAW source symbol (., B, C, D, K, S, T, X, k, x) is assigned a sound, rest, accent, or timing meaning.
- No source skeleton is compiled directly to MIDI.
- No named iqa' pattern is promoted or connected to the default generator.
- Swing, ornamentation, regional variants, and sound-library mapping need reviewed definitions.
- The current generator continues using its generic meter-aware starter groove.

Production requires traceable provenance, rights/licensing review, explicit semantics, regional context where relevant, qualified human review, and regression fixtures.
