# MAQAM DAW Knowledge v2 — Source Diff Audit

- New archive: `maqam-daw-knowledge.zip`
- SHA-256: `ae35b93157ad47342e842cad3b1eb6a8d4ae6cb16329c507558b6528c4651117`
- Size: 228,820 bytes (53 files; 894,544 uncompressed bytes)
- Baseline archive: 187,701 bytes (48 files)
- Comparison: 5 added, 0 removed, 5 changed, 43 unchanged.
- Structural validator: PASS (`tools/validate.py` from the new archive).

## Added files

- `maqam-daw/african.yaml` (42,626 bytes)
- `maqam-daw/engine-architecture.yaml` (29,921 bytes)
- `maqam-daw/rest_of_world.yaml` (73,799 bytes)
- `maqam-daw/rhythms.african.yaml` (7,380 bytes)
- `maqam-daw/rhythms.world2.yaml` (2,791 bytes)

## Changed files

- `maqam-daw/harmony.yaml` — 8,820 -> 9,351 bytes; adds `pachelbel_canon` and `romantic_chromatic_cadence`. The latter is explicitly marked `verify` and `todo`. Progressions: 33 -> 35.
- `maqam-daw/maqamat.yaml` — 7,554 -> 9,123 bytes; adds `raga_bhairav`, `raga_todi`, `hirajoshi`, `in_sen`, `yo_scale`, `pelog_approx`, `slendro_approx`, and `chromatic`. Scales: 36 -> 44. Approximate / verify entries remain research-only.
- `maqam-daw/notes.manual.yaml` — 1,988 -> 4,250 bytes; expands open work around intonation-school variants, ornaments, instrument IDs, maqam sayr/jins grammar, missing Arabic rhythm families, wasla sequencing, audio references, structured arrangement constraints, role generators, vocal/prosody modeling, golden-song QA, and lane-role normalization.
- `maqam-daw/open-notes.md` — 62,875 -> 83,009 bytes; expanded research notes. Preserve prose as source material; do not silently convert it into executable rules.
- `maqam-daw/tools/validate.py` — 5,343 -> 5,371 bytes; minor validator change. The new copy passes its own structural validation.

## Validator results from v2

- Genre cards: 260
- Maqamat/scales: 44
- Rhythm patterns: 182
- Chords: 24
- Progressions: 35
- Taxonomy coverage: 260/260
- Validator output: `لا مشاكل`

## Integration policy

1. Preserve v2 as an immutable, versioned source snapshot; never overwrite v1.
2. Import records with source IDs, source file, source hash, and review state intact.
3. Structural validation is not musical validation. Entries marked `verify`, `todo`, approximate, or lacking provenance remain `research_only` and cannot enter production generation.
4. Do not translate rhythm glyphs to MIDI until symbol semantics and lane-role mappings are defined and tested.
5. Do not infer maqam sayr, jins transitions, ornaments, or chord semantics from names alone.
6. Treat `engine-architecture.yaml` as design input. Running engine contracts and tests remain implementation authority; reconcile design fields explicitly rather than replacing code contracts wholesale.

## Binary archival status

This audit is committed independently of the ZIP payload. The GitHub text-file interface does not accept a local binary path; the 228,820-byte ZIP still needs a binary-capable upload path before it can be claimed as stored in the repository. The archive is available in the current work session at `/mnt/data/maqam-daw-knowledge.zip`.
