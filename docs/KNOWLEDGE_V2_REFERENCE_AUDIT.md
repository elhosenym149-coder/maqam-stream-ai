# MAQAM DAW knowledge v2 — reference graph audit

This report is based on the exact user-supplied v2 archive, extracted and parsed without changing source records. Structural validation passed, but this report separately checks whether references used by genre cards resolve to concrete source records.

## Inventory used

- Genre/style cards: 260
- Rhythm patterns: 182
- Maqam/scale records: 44
- Harmony source records: 24 chord definitions + 35 progression definitions
- Rhythm references in genre cards: 556
- Maqam/scale references in genre cards: 1,072
- Chord-vocabulary references in genre cards: 780
- Progression references in genre cards: 26

## Unresolved references

### Rhythm IDs — 6 references

| Genre card | Unresolved source ID |
|---|---|
| `arabic.egyptian_popular.nubian` | `nubian_clap` |
| `arabic.modern_hybrid.arab_rap` | `trap_basic` |
| `arabic.modern_hybrid.arab_rap` | `boom_bap_basic` |
| `arabic.modern_hybrid.oriental_rock` | `rock_basic` |
| `hiphop.boom_bap` | `boom_bap_basic` |
| `jazz.nu_jazz` | `nu_jazz_break` |

### Progression IDs — 14 unique IDs / 26 references

`i`, `i-bII`, `i-bVI`, `i-bVI-bIII-bVII`, `i-bVI-bVII`, `i-bVII-bVI-V`, `i-iv`, `i-iv-V`, `i7`, `i7-iv7`, `ii7-V7`, `modal_vamp`, `pedal_point`, `power_chords`.

These are source-card progression labels and are not exact IDs in the current harmony progression registry. Do not silently translate them into another progression or infer Roman-numeral semantics. They remain unresolved until an explicit reviewed mapping or source definition is supplied.

### Chord-vocabulary IDs — 2 unique IDs / 18 references

`major` and `minor` are used in genre cards but do not exactly match the harmony registry IDs (`maj`, `min`, etc.). Do not alias these automatically until the mapping is explicitly reviewed and recorded.

## Resolution policy

- Keep every source record and reference unchanged.
- A missing or ambiguous reference is a hard unresolved link for production use.
- Keep the parent genre card research-only until its referenced data and review status satisfy the production gate.
- A source card's structural presence or validator success is not proof that its musical claims are correct.
- Never infer chord qualities, progression equivalence, rhythm glyph meanings, or production approval from a name match alone.

## Next implementation actions

1. Add a deterministic v2 graph-audit command that reports these counts and unresolved IDs from the archive.
2. Add regression tests for all unresolved IDs so they cannot disappear silently.
3. Create reviewed, provenance-backed mappings only after musical review; no mappings are approved by this audit.
4. Wire resolved, reviewed genre profiles into the per-section/per-role source map and generation stages.
