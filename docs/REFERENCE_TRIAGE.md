# SR-12 Weighted Reference Triage

**Audit snapshot:** 2,014 weighted links across 206 genre/style cards; 1,964 resolve to existing source records (all research-only), and 50 links across 21 unique values are unresolved.

**Policy:** This is a semantic triage, not an alias map. No alias is created, no source record is fabricated, and no production behavior changes from this report. CI now confirms the exact source reference field for every value: `major`/`minor` occur in `chord_vocabulary_refs`; the Roman-numeral and technique labels occur in `progression_refs`; rhythm names occur in `rhythm_refs`. This makes the descriptor/formula grouping evidence-based at the field level, but expert/source review is still required before executable behavior.

## A. Chord-quality descriptors — not canonical IDs

| Value | Source field | Unresolved links | Triage |
|---|---|---:|---|
| major | `chord_vocabulary_refs` | 9 | Chord-quality descriptor candidate; model as a quality/property or reference a future canonical quality vocabulary, not a chord ID by assumption. |
| minor | `chord_vocabulary_refs` | 9 | Chord-quality descriptor candidate; same treatment as major. |

Subtotal: 18 links.

## B. Inline progression formulas — not aliases

| Value | Source field | Unresolved links | Triage |
|---|---|---:|---|
| i-bVII-bVI-V | `progression_refs` | 5 | Roman-numeral progression formula candidate. |
| i-iv-V | `progression_refs` | 5 | Roman-numeral progression formula candidate. |
| i-bVI-bIII-bVII | `progression_refs` | 4 | Roman-numeral progression formula candidate. |
| i-bII | `progression_refs` | 2 | Roman-numeral progression formula candidate. |
| i | `progression_refs` | 1 | Single-degree/tonic formula candidate; needs context before interpreting as a full progression. |
| i-bVI | `progression_refs` | 1 | Roman-numeral progression formula candidate. |
| i-bVI-bVII | `progression_refs` | 1 | Roman-numeral progression formula candidate. |
| i-iv | `progression_refs` | 1 | Roman-numeral progression formula candidate. |
| i7 | `progression_refs` | 1 | Chord symbol or one-chord vamp candidate; distinguish chord vocabulary from progression. |
| i7-iv7 | `progression_refs` | 1 | Chord/progression formula candidate. |
| ii7-V7 | `progression_refs` | 1 | Chord/progression formula candidate. |

Subtotal: 23 links. These should eventually enter a typed progression grammar with explicit tonal context, degree quality, extensions, and source provenance. They must not be registered as aliases to unrelated chord IDs.

## C. Harmonic/arrangement technique descriptors

| Value | Source field | Unresolved links | Triage |
|---|---|---:|---|
| modal_vamp | `progression_refs` | 1 | Harmonic behavior/arrangement descriptor, not necessarily a named progression. |
| pedal_point | `progression_refs` | 1 | Bass/harmonic technique descriptor, not a chord or progression ID. |
| power_chords | `progression_refs` | 1 | Chord voicing/texture descriptor, not a progression ID. |

Subtotal: 3 links. These likely belong in typed harmony/arrangement traits rather than the current progression/chord reference namespace.

## D. Missing rhythm-pattern candidates

| Value | Source field | Unresolved links | Triage |
|---|---|---:|---|
| boom_bap_basic | `rhythm_refs` | 2 | Candidate named rhythm pattern; source record/provenance needed. |
| nu_jazz_break | `rhythm_refs` | 1 | Candidate named rhythm pattern; source record/provenance needed. |
| nubian_clap | `rhythm_refs` | 1 | Candidate regional rhythm pattern; source/expert review needed. |
| rock_basic | `rhythm_refs` | 1 | Candidate named rhythm pattern; source record/provenance needed. |
| trap_basic | `rhythm_refs` | 1 | Candidate named rhythm pattern; source record/provenance needed. |

Subtotal: 6 links. Do not generate placeholder rhythm records. First locate a traceable definition or create a properly sourced expert-reviewed record.

## Count reconciliation

| Triage class | Links |
|---|---:|
| Chord-quality descriptors | 18 |
| Inline progression formulas | 23 |
| Harmonic/arrangement technique descriptors | 3 |
| Missing rhythm-pattern candidates | 6 |
| **Total** | **50** |

21 unique values are represented. The classification is provisional and does not change lookup behavior. Existing 1,964 resolved references remain research-only until their target records pass the production gates.

## Implementation consequences

1. Split reference fields by semantic type: chord quality, chord symbol, progression formula, rhythm pattern, and arrangement/harmonic technique.
2. Add a progression parser only after the source's Roman-numeral convention and tonal context are documented. Keep the original formula string alongside any normalized representation.
3. Add rhythm records only with provenance, license, meter, notation semantics, and human review.
4. Add aliases only when a source-backed canonical equivalence is demonstrated and tested.
