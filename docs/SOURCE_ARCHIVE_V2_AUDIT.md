# MAQAM DAW source archive v2 audit

## Exact archive comparison

The user-provided archive was compared file-by-file against the previously preserved archive in this branch.

| Measure | Previous archive | New archive |
|---|---:|---:|
| ZIP size | 187,701 bytes | 228,820 bytes |
| ZIP SHA-256 | 28c5117df18fe793b42cacee02a647198a20f6818147fa2d653a75396ce32989 | ae35b93157ad47342e842cad3b1eb6a8d4ae6cb16329c507558b6528c4651117 |
| Files inside | 48 | 53 |
| YAML | 45 | 50 |
| Python utilities | 2 | 2 |
| Markdown | 1 | 1 |
| Added files | — | 5 |
| Changed existing files | — | 5 |
| Unchanged files | — | 43 |
| Removed files | — | 0 |

The standalone engine-architecture.yaml is byte-identical to maqam-daw/engine-architecture.yaml inside the new ZIP (29,921 bytes; SHA-256 4435288ce9d72d0850311918949dc729cee4e268c5319637734acdb709a6e6bf).

## Added files

| File | Size | SHA-256 | Contents |
|---|---:|---|---|
| maqam-daw/african.yaml | 42,626 | 2f2b6a2e3b1e5d29174c1e3da66fe46529093c4496814a1d1c84017a5c28dff9 | 18 multi-document African genre cards |
| maqam-daw/engine-architecture.yaml | 29,921 | 4435288ce9d72d0850311918949dc729cee4e268c5319637734acdb709a6e6bf | Engine architecture v0.2 |
| maqam-daw/rest_of_world.yaml | 73,799 | 903fc8a133a5dcc8010514fcab14f9096b2ed95ff31dbb13c42f22ce55d82555 | 36 multi-document world styles |
| maqam-daw/rhythms.african.yaml | 7,380 | 5c21828e1bab5cfcb1c299766729cd487ec3eecbdebe15e93102af0b8d9fe909 | 17 African rhythm patterns |
| maqam-daw/rhythms.world2.yaml | 2,791 | 14012a21e1383f234e02ccde5b6c02a490dc438d6f312299133075d413b33604 | 8 additional world rhythm patterns |

## Changed files

| File | Previous bytes | New bytes | New SHA-256 | Material change |
|---|---:|---:|---|---|
| maqam-daw/harmony.yaml | 8,820 | 9,351 | 83a79bc078fa0cb45c0141b57bdd6b59153db832613efaca41d666a6d065444c | 33 → 35 progressions; adds Pachelbel canon and romantic chromatic cadence |
| maqam-daw/maqamat.yaml | 7,554 | 9,123 | f426f3a44545e9dae25ec9c73bc8380fe65f3833f2f94a11fcdd82bce0046231 | 36 → 44 scale/maqam records |
| maqam-daw/notes.manual.yaml | 1,988 | 4,250 | f6e34be33e1c7910c14e1292557c854d3e9cf67906cd369579365b3cb31b287d | Adds explicit open implementation questions |
| maqam-daw/open-notes.md | 62,875 | 83,009 | ff70fc464ff639775cdb7be9a5ec988be3d912dd10f81797cf7084af577bcebf | General items 9→17; review 248→335; continuation 136→164; references 121→174 |
| maqam-daw/tools/validate.py | 5,343 | 5,371 | 7108cf9afb63cbc62c65506606d640dddb2ff9f19aa0e31002a85fad7598f55d | Adds engine-architecture.yaml to the validator's library-file allowlist |

The eight added scales are Raga Bhairav (approx.), Raga Todi (approx.), Hirajoshi, In scale/Miyako-bushi, Yo scale, Pelog (approximate), Slendro (approximate), and chromatic. Their names and approximation labels are retained exactly from the source; no claim of authoritative intonation is implied.

## Validation results

Both archives were extracted and validated with their own bundled tools/validate.py:

- Previous: 206 genre cards; 36 maqam/scale records; 157 rhythms; 24 chords; 33 progressions; tree coverage 206/260; validator reported no problems.
- New: 260 genre cards; 44 maqam/scale records; 182 rhythms; 24 chords; 35 progressions; tree coverage 260/260; validator reported no problems.

This is a structural validation result, not proof that every musical claim, rhythm glyph, scale intonation, arrangement rule, source license or production recommendation is correct.

## Architecture v0.2 — implementation contract extracted from the source

The YAML is explicitly marked version 0.2 and status design_only. It specifies:

1. SongBrief with weighted genres, mood, optional tempo/tonic/maqam, vocal/lyrics, source map, arrangement strictness, seed, constraints and references.
2. Per-section × per-role source_map, with primary source, fields taken, influence strength and secondary weighted sources.
3. A master clock: global tempo, meter per section, tonic, scale/maqam and swing; precedence is explicit user value → drums source → bass source → brief default.
4. A modular pipeline: intent parser; blend resolver; structure planner; tonal planner; harmony; rhythm; melody; arranger; performance; humanizer; production; renderer.
5. Hard constraints versus soft preferences, seeded probability distributions, conditional weight changes, reproducibility and explainability.
6. User controls for source/strength/mix/lock/mute/solo/density/variation per role, plus per-section overrides and locks.
7. Remix operations: reroll by scope, shift weights, swap roles, transfer style, morph, extend/cut, undo/redo and per-operation explanations.
8. SongState with brief, master clock, source map, plan, performance, mix plan, locks and version-tree/explain history.
9. MVP slices A, B, C, C2 and D, with golden-song listening regression and human feedback.

The source itself also lists unresolved requirements: role-to-card field formalization, conflict rules, clock adaptation, maqam sayr/jins and regional intonation, modal harmony/substitutions/voicings, fills/tala/iqa/polyrhythm, melodic grammar/ornaments/prosody, orchestration constraints, instrument/acoustic/sample-library models, production chains and project/export formats.

## Repository handling

The new archive was not silently substituted for the previous source archive. The exact user upload remains the source of v2, and this audit records its hash and file-level delta. The original binary still needs to be copied into the repository as a versioned archive; the current GitHub connector path used for this work does not accept a local binary path for repository upload. The extracted design and code work are tracked separately, and source records remain research-only until their review gates pass.


## Architecture source preservation update

The exact standalone engine-architecture.yaml has now also been preserved in the repository at knowledge/source/engine-architecture-v0.2.yaml. The v2 binary ZIP itself remains attached to the source audit; the exact file-level diff, archive hash and validation results are recorded here.
