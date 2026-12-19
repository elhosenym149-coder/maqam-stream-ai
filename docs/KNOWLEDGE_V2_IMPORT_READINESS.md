# Knowledge v2 import readiness

## Source integrity and structural checks

- Archive SHA-256: `ae35b93157ad47342e842cad3b1eb6a8d4ae6cb16329c507558b6528c4651117`
- 53 files; 5 added, 5 changed, 43 unchanged, 0 removed versus prior archive.
- Structural validator: PASS.
- 260 genre cards; no duplicate card IDs found in the YAML stream audit.
- Taxonomy coverage: 260/260.
- 44 maqam/scale records; 182 rhythm patterns; 24 chords; 35 progressions.

## Review workload

- 165 genre cards carry `verify` flags.
- 118 genre cards carry `todo` flags.
- Flags can coexist; they are not counts of unique cards to add together.
- New raga / Asian / Indonesian scale values are explicitly approximate or marked for verification. They must not be treated as validated melodic grammar.
- New chord progression `romantic_chromatic_cadence` is explicitly marked `verify` and `todo`.

## Rhythm adapter blocker

- 132 distinct lane names occur across the rhythm library, across 189 source-file/lane pairs and 148 patterns with lane maps.
- Observed glyph alphabet: `.`, `B`, `C`, `D`, `G`, `H`, `K`, `M`, `N`, `O`, `P`, `R`, `S`, `T`, `W`, `X`, `b`, `h`, `r`, `t`, `x`.
- Lane names mix kit pieces, pitched instruments, role parts, and alternate spellings (for example `kick`, `bass_303`, `tabla_theka`, `guitar_ostinato`, `kora_melody`).
- Therefore the importer must preserve raw lane names and glyph strings. A separate reviewed alias map is required before assigning canonical roles or producing MIDI events.
- Existing structural validator checks pattern lengths and references, not the musical meaning of glyphs.

## Required next implementation slices

1. [x] Add archive-aware loading with safe ZIP path handling and stable source hashes (`load_knowledge_archive`, `KnowledgeIndex.from_archive`).
2. [x] Normalize source category and record IDs while retaining original payload, path, and member hash.
3. [in progress] Export a source-context-preserving lane review template with `tools/export_lane_review_template.py`; the exact-match registry now supports source-path-scoped mappings, but human-reviewed role assignments and provenance are still required before use.

Generate the TSV from the supplied v2 ZIP with:

```bash
python tools/export_lane_review_template.py path/to/maqam-daw-knowledge-v2.zip
```

The template preserves the source file + exact lane label as the identity key, lists pattern IDs and observed raw symbols, and leaves `canonical_role`, provenance and confidence blank. Every row starts as `research_only`; no role is inferred.
4. Add a rhythm event schema with symbol semantics per source library; reject unknown symbols.
5. Connect reviewed patterns to the rhythm compiler only after grid, meter, subdivision, accent, and lane mapping validation.
6. Add maqam/raga-specific melodic grammar separately from interval lists (sayr, ascent/descent, characteristic phrases, cadence, tuning system).
7. Add progression parsing/validation that preserves Roman numeral strings as source text until their tonal semantics are explicitly modeled.

## Safety state

All v2 records remain `research_only`. Structural validation passing does not promote them to production. Promotion requires review status, structured provenance, license metadata review, and domain-specific musical validation.
