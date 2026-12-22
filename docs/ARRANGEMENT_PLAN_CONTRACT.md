# Integrated Arrangement Plan Contract — v1.0

Status: implemented as an opt-in orchestration path through the `maqam-stream render-plan` CLI and local API endpoint `POST /v1/render-plan`.

## Purpose

This contract connects the independent musical engines into one explicit, review-gated arrangement. It is separate from the legacy `generate` brief path, so existing generation output and behavior remain unchanged.

## Top-level fields

- `schema_version`: exactly `"1.0"`.
- `title`, `tempo_bpm`, `meter`, and `root_midi`.
- `maqam`: one complete record satisfying `maqam_schema`, marked `reviewed` or `approved`, with structured provenance.
- `tuning_variant_id`: the exact tuning variant used by the melody.
- `harmony.chords[]` and `harmony.progressions[]`: explicit records satisfying `harmony_schema`.
- `bass.patterns[]`: reviewed explicit monophonic patterns.
- `bass.progressions[]`: reviewed progressions whose steps explicitly bind `duration_quarters`, `bass_root_midi`, and `bass_pattern_id`.
- `rhythm`: a reviewed record satisfying `rhythm_schema` and matching the arrangement meter.
- `drum_map`: explicit mapping from `dum`, `tak`, and/or `other` to MIDI note numbers. No General MIDI mapping is assumed by the compiler.
- `default_drum_duration_ticks`: explicit duration used when a stroke has no `duration_ticks`.
- Optional `rhythm_variant`: required when the rhythm has variant-specific strokes.
- `sections[]`: ordered arrangement sections.

## Section contract

Each section supplies:
- `name`, `bars`, and `energy`.
- `harmony_progression_id` and explicit `harmony_root_midi`.
- `bass_progression_id`.
- Either explicit `melody.events[]` or `melody.auto_generate: true`.
- Automatic melody mode requires a selected reviewed `sayr_id`; it derives a deterministic starter phrase from that sayr and the section's energy. If `cadence_id` is supplied, the selected sayr must contain the cadence endpoint and the generated phrase closes on it. This is a usable first-draft phrase, not expert-authored melodic composition. Do not combine `auto_generate: true` with explicit events.
- For explicit melody, each event has integer `start_quarters`, `duration_quarters`, `velocity`, and `octave`, plus either:
  - explicit `degree` within the selected tuning variant; or
  - `sayr_id` on the melody object and `sayr_step` on every event.
- Optional `cadence_id`: the final melody degree must equal the last degree in that reviewed cadence.
- Optional `jins_segments[]`: each segment contains `jins_id`, `start_event`, and exclusive `end_event`; every melody degree in that event range must belong to the selected jins.
- Optional `ghammaz_event_index`: the referenced melody event must use the maqam's explicitly defined `ghammaz_degree`.

Melody is monophonic and events must be time-ordered and non-overlapping. The compiler does not generate missing degrees or fill gaps.

## Timing and meter

The current harmony and bass progression contracts express durations in whole quarter notes. Therefore, each section's bar length must resolve to an integer number of quarter notes, and the sum of each referenced harmony/bass progression must exactly fill the section. Fractional-quarter section lengths are rejected rather than rounded. Rhythm subdivisions are derived from the actual denominator beat and must divide its tick length exactly. Stroke durations may not cross a bar boundary.

## Export behavior

The compiler creates four editable MIDI Type 1 tracks:
- Melody: selected maqam tuning; monophonic pitch bend.
- Bass: explicit roots and reviewed bass pattern events.
- Harmony: explicit chord intervals and progression steps.
- Drums: reviewed rhythmic stroke grid and caller-supplied sound map.

Microtonal melody uses the existing monophonic pitch-bend channel. Harmony is rendered through an eight-member lower-zone MPE channel-per-note track; bass is rendered through a one-member upper-zone MPE track. The current renderer uses a configured ±200-cent pitch-bend range and fails closed when member-channel capacity or bend range is exceeded. This is MIDI 1.0 MPE encoding only: compatibility with specific DAWs, instruments, and hardware receivers still requires external audition. The compiler reports that external DAW audition has not been performed.

## Safety and source boundaries

- Every embedded maqam, chord, harmony progression, bass pattern, bass progression, and rhythm record must pass structural validation and explicit review-status gates.
- Structured provenance fields must be present. Non-empty license metadata is not independent legal verification.
- The MAQAM DAW source archive remains unchanged and research-only. Its Roman-numeral-like progression tokens and rhythm symbols are not automatically translated into executable records.
- The compiler does not infer chord quality, harmonic function, chord roots, bass roots, sound-to-MIDI mappings, or maqam sayr. Automatic melody mode only realizes a sayr and cadence explicitly selected in the plan.
- The original `generate` command remains unchanged.
