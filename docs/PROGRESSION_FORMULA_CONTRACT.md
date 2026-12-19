# Symbolic Progression Formula Contract

**Status:** Implemented as a research-only lexical parser. No formula is production-ready.

## Purpose

Genre cards contain progression-reference strings such as `i-bVII-bVI-V`, `i-iv-V`, `ii7-V7`, and `i7`. These are not canonical progression IDs. The parser now separates hyphen-delimited terms and reuses the chord-symbol lexer to preserve:

- source token text;
- optional flat/sharp accidental;
- Roman-degree spelling and case;
- suffix text exactly as supplied;
- explicit repeat suffixes such as `x8`.

## Deliberate non-interpretation

A successful parse means only that each term matches the supported symbolic token shape. It does **not** establish:

- the tonal center or scale against which degrees are measured;
- whether the formula is major/minor/modal or a maqam-derived system;
- chord root pitches, chord quality, extensions, inversions, or voicing;
- whether a term denotes a chord, a bar-level event, or a repeated vamp;
- meter, bar count, beat count, or duration;
- bass roots, voice-leading, or MIDI notes.

The parser returns `symbolic_unresolved`, not an executable progression. Empty terms and unknown descriptors are retained and cause an unresolved result; they are never silently discarded.

## Examples

| Source formula | Lexical result | Execution status |
|---|---|---|
| `i-bVII-bVI-V` | four symbolic terms | blocked pending harmonic convention review |
| `i-iv-V` | three symbolic terms | blocked pending harmonic convention review |
| `ii7-V7` | two symbolic terms with suffixes | blocked pending chord-symbol review |
| `i7` | one symbolic term | blocked; could be a chord label or vamp |
| `i-modal_vamp-V` | unknown middle term preserved | unresolved |

## Promotion requirements

Before any formula becomes a production progression, a reviewed mapping must specify its tonal/maqam context, degree-to-pitch interpretation, chord construction, harmonic timing, bar semantics, regional/style variant where applicable, provenance and rights, and a qualified review decision. The result must then pass the existing explicit harmony schema and arrangement compiler. This parser alone never promotes records.
