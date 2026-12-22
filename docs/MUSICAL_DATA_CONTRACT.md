# Musical Data Contract — v0.1

This contract separates musical intent from a particular AI model, generator, DAW, or MIDI library.

## Brief object

```json
{
  "schema_version": "0.1",
  "title": "Arab Pop / Nahawand sketch",
  "tempo_bpm": 105,
  "meter": {"numerator": 4, "denominator": 4},
  "tonal_center": {"midi_note": 60, "label": "C"},
  "maqam": "nahawand",
  "style": ["arab_pop", "trap"],
  "sections": [
    {"name": "intro", "bars": 4, "energy": 0.25},
    {"name": "verse", "bars": 8, "energy": 0.45},
    {"name": "chorus", "bars": 8, "energy": 0.9}
  ],
  "roles": ["melody", "bass", "harmony", "drums"],
  "seed": 17
}
```

## Event representation

A musical event must preserve:
- `start_tick`, `duration_ticks`, and `ticks_per_quarter`.
- `pitch_cents` (absolute cents relative to MIDI note 0) or an explicit drum key.
- `velocity`, role, track, and optional articulation/ornament.
- source knowledge IDs, engine version, generation seed, and warnings when available.

## Timing

The internal contract uses integer ticks. Tempo and meter are explicit. A meter's denominator determines the beat unit; a bar length is not assumed to be four quarter notes.

## Pitch and microtones

MIDI note numbers alone are insufficient for maqam work. Internally preserve pitch in cents. Export may use MIDI pitch bend, MPE, or another supported representation. The legacy/lead renderer uses pitch bend on a monophonic track. The integrated arrangement renderer additionally supports MIDI 1.0 MPE channel-per-note rendering for harmony and bass, with explicit member-channel allocation and fail-closed capacity/range checks. Receiver and DAW compatibility remains subject to external audition.

## Knowledge pack contract

A knowledge pack must include:
- `knowledge_schema_version`
- stable IDs and human-readable names
- language/region/style tags
- structured musical attributes
- source/provenance and license metadata
- confidence/review status
- explicit unknown or disputed values rather than guessed values

## Compatibility

Readers must reject unknown major schema versions, preserve unknown optional fields when practical, and never silently coerce microtonal data to 12-TET.
