# MAQAM DAW Knowledge — Source Audit

**Source archive reviewed:** user-uploaded `maqam-daw-knowledge (1).zip`  
**Repository path:** `knowledge/source/maqam-daw-knowledge.zip` (original ZIP committed; CI validation passed)  
**Audit date:** 2026-12-18  
**Status:** Source archive committed and CI-verified; musical expert review remains open.

## 1. Archive inventory

The uploaded archive contains 48 files (45 YAML, 2 Python utilities, 1 Markdown file), with the original directory structure retained inside the original ZIP archive.

| Knowledge area | Count / contents |
|---|---:|
| Genre/style cards | 206 records |
| Rhythm patterns | 157 records across 14 rhythm files |
| Maqamat and scales | 36 records |
| Harmony vocabulary | 24 chords and 33 progressions |
| Genre taxonomy | 20 top-level families; 260 leaf paths |
| Manual open items | 9 general notes |
| Open review flags | 248 |
| Open completion/TODO flags | 136 |
| Missing reference flags | 121 |

All 206 genre-card IDs are unique. The genre tree currently has cards for 206 of its 260 leaf paths; 54 leaves do not yet have a corresponding card.

## 2. Files and knowledge domains

- `genre-tree.yaml`: hierarchical style/genre taxonomy.
- Regional and global genre files: Arabic (Egyptian popular, tarab, classical forms, Levantine, Gulf, Iraqi, Maghrebi, Yemeni/Sudanese, modern hybrid), Middle East/Central Asia, blues, rock/alternative, metal, pop, hip-hop, electronic, R&B/soul/funk, folk/country, Latin, Caribbean, jazz, and religious/spiritual traditions.
- `rhythms.*.yaml`: regional and genre-linked rhythmic patterns.
- `maqamat.yaml`: maqam and scale reference vocabulary.
- `harmony.yaml`: chord and progression libraries.
- `genre-card.template.yaml`: source card template.
- `notes.manual.yaml` and `open-notes.md`: manually recorded and generated outstanding work.
- `tools/validate.py` and `tools/collect_notes.py`: original source validation and open-item collection utilities.

## 3. Validation actually run

The uploaded archive's own `tools/validate.py` was executed against the extracted source. It exited with status 0 and reported:

- 206 genre cards
- 36 maqam/scale entries
- 157 rhythm entries
- 24 chords
- 33 progressions
- Taxonomy coverage: 206/260 leaves
- `لا مشاكل` (no validation problems)

The coverage figure is not 100%; the validator's success means the source's declared cross-references and structural checks passed, not that every taxonomy leaf has a card or that every musical claim has been independently verified.

## 4. Importer compatibility work

The repository importer now supports:
- YAML multi-document streams (used by the genre-card files).
- Keyed record maps in `rhythms.*.yaml` and `maqamat.yaml`, using map keys as importer metadata IDs while leaving each payload unchanged.
- Genre cards that contain nested `rhythms` lists, without mistaking those lists for top-level record collections.
- Preservation of original field names, nested values, and source paths.

The importer reports 411 source items when the complete directory is loaded: 206 genre cards, 157 rhythm records, 36 maqam/scale records, 9 manual notes, plus the template, taxonomy tree, and harmony reference document. The 4 no-ID warnings apply to the template, taxonomy, harmony reference document, and manual notes; these structures are preserved rather than assigned invented IDs.

## 5. Review boundaries and open work

- Structural validation is not expert verification of maqam intonation, regional variants, genre history, instrumentation, arrangement, or rhythmic authenticity.
- `open-notes.md` is part of the source and must remain available; its TODO/verify/reference counts are not silently cleared by import.
- The source contains provisional IDs and explicit TODO/verify markers. The importer does not promote such records into production-ready musical facts.
- The 54 taxonomy leaves without cards remain a coverage gap.
- Next adapters should map source records into the engine's versioned genre, rhythm, maqam, harmony, and arrangement contracts while retaining a lossless link to the original source record and its provenance.

## 6. Repository packaging status

The original ZIP is committed unchanged at `knowledge/source/maqam-daw-knowledge.zip` on the working branch. The source archive validation workflow successfully restored it and checked the expected 411 imported source items and four structural no-ID warnings. The PR remains open pending final review.


## 7. Manual source review findings

The nine entries in `notes.manual.yaml` are tracked in [SOURCE_REVIEW_QUEUE.md](SOURCE_REVIEW_QUEUE.md). They explicitly identify unresolved work in regional maqam intonation, ornament definitions, provisional instrument IDs, maqam sayr, missing jins definitions, missing named rhythms, wasla/sequence structure, audio-reference linking, and missing era values for Saidi/Nubian cards.

A full-archive CI audit observed the rhythm skeleton symbol alphabet `.`, `B`, `C`, `D`, `K`, `S`, `T`, `X`, `k`, `x`. The source notes do not define these symbols completely. No symbol-to-stroke conversion is assumed. The generator therefore retains its generic rhythm fallback until the notation key is documented and reviewed.


## 8. Weighted reference graph audit

The source-aware resolver inspected all 206 normalized genre cards and their weighted rhythm, maqam, progression, and chord-vocabulary references. CI found 2,014 links: 1,964 resolve to source records and remain `research_only`; 50 return `not_found`. Unresolved labels include `major`, `minor`, several progression names, and rhythm labels such as `boom_bap_basic` and `nubian_clap`. These must be triaged as aliases, inline descriptors, or genuinely missing source records; they are not automatically converted into new records.

The Muwashshah sample card has 14 weighted references, all resolving to research-only source records.


## 9. Maqam source field audit

A dedicated read-only CI audit now prints all 36 records and summarizes their actual field coverage. The current archive snapshot reports:

| Source property | Observed coverage |
|---|---:|
| Maqam/scale records | 36 |
| Records with a `cents` array ending at 1200 | 36 |
| Records marked `microtonal: true` | 9 |
| Records containing `ajnas` | 12 |
| Records containing `alt_upper` | 3 |
| Records with `verify: true` | 4 |
| Records with a `todo` field | 4 |
| Records with a `sayr` field | 0 |
| Records with a `ghammaz` field | 0 |
| Records with a `cadences` field | 0 |
| Records with an `ornaments` field | 0 |

The source list contains 19 named maqam/dastgah-style entries followed by 17 general scale records. Cent-array lengths are: 29 records with 8 values, 2 with 6, 3 with 7, and 2 with 9; every array includes the 1200-cent octave endpoint. The existing source resolver explicitly removes that endpoint only when it accepts a reviewed record. The staging profile preserves the original array and records `octave_endpoint_present`; the raw archive is unchanged.

The source `ajnas` entries contain a jins label and a single `degree` value. They do not provide jins interval definitions or an explicit degree-numbering convention. The three `alt_upper` entries are retained as alternate-upper-jins descriptors, not converted into executable transitions. The source has no sayr, ghammāz, cadence, or ornament fields. Four records (`shur`, `chahargah`, `homayun`, and `huseyni`) carry explicit verification/TODO flags; these flags remain open. The `tonic_default` values, including `E-half-flat`, remain source metadata and are not silently converted to MIDI roots.

### Mapping decision

- `cents`: preserve as source tuning candidate; octave closure is explicit. A reviewed variant and source/region context are still required.
- `tonic_default`: preserve as a source string; arrangement plans continue to require an explicit `root_midi`.
- `ajnas` and `alt_upper`: preserve as source descriptors; do not turn a start-degree field into a degree-membership array without confirming numbering and semantics.
- `microtonal`: preserve as a source flag; do not use it as a substitute for interval validation or a regional tuning model.
- `verify`, `todo`, and `notes`: retain as review evidence; never clear them during normalization.

These source records are not sufficient to populate the full executable maqam contract. In particular, sayr, ghammāz, cadence, ornament behavior, regional tuning variants, structured provenance/licensing, and qualified review must be supplied before an executable arrangement can rely on them.


## 10. Rhythm source field audit

A read-only CI audit now inspects all 157 source rhythm records across the `rhythms.*.yaml` files. The snapshot reports:

| Source property | Observed coverage |
|---|---:|
| Rhythm records | 157 |
| Records with meter, steps, skeleton, tempo range, and fill_variants fields | 157 each |
| Records with a `grid` field | 116 |
| Records with a `lanes` object | 123 |
| Records with notes | 67 |
| Records with `verify: true` | 130 |
| Records with a `todo` field | 37 |
| Records with explicit `strokes` or `events` arrays | 0 |
| Empty skeleton / zero-step records | 10 |

All non-whitespace skeleton lengths match their declared `steps_per_bar` values; the 10 empty skeletons have zero steps. Fill variants are present as a field on all records: 137 have none, 18 have one, and 2 have two. The skeleton/fill symbol alphabet is `.`, `B`, `C`, `D`, `K`, `S`, `T`, `X`, `k`, `x`.

The raw meter values include conventional fractions and unresolved forms: `4/4` (108), `2/4` (13), `6/8` (11), plus values such as `12` and `free`. The 116 grid values are `sixteenth` (72), `eighth` (40), and `triplet12` (4). These values are preserved as source metadata; no subdivision interpretation is added beyond the existing explicit meter parser.

The `lanes` field is a map of source lane/part names to strings, not a uniform drum-stroke array. Lane names include percussion roles (kick, snare, hihat, claps), regional instruments (bendir, mirwas, qraqeb, guembri), and pitched parts (bass, guitar, accordion, piano, etc.). Its raw character alphabet is different from the skeleton/fill alphabet and includes note-like characters; for example, a bass lane can contain repeated `Bb` text. Therefore neither alphabet may be mapped globally to `dum`, `tak`, rests, or MIDI notes.

### Mapping decision

- `meter`, `steps_per_bar`, `tempo_range`: preserve source values. Fractional meter strings can be parsed structurally; `12` and `free` remain unresolved meter forms.
- `skeleton` and `fill_variants`: preserve exact strings and offsets; keep the source alphabet opaque until its notation key is documented.
- `grid`: preserve the exact grid label; `triplet12` requires source clarification before timing conversion.
- `lanes`: preserve the lane-name map verbatim. Future execution must use lane-specific parsers for percussion, pitched bass, and instrumental ostinatos rather than one shared character-to-drum map.
- `notes`, `todo`, `verify`, `feel`, `swing_ratio`: preserve as review/source metadata.

The rhythm adapter now copies these fields into its normalized staging profile and marks grid, lane, and stroke interpretation as review-required. CI compares the normalized copies against every original source payload. No rhythm is production-ready and no source symbol is translated into MIDI.


## 11. Genre form and arrangement source audit

A separate audit covers exactly 206 genre/style cards; the reusable `genre-card.template.yaml` is excluded from the card count. The snapshot shows:

| Source property | Observed coverage |
|---|---:|
| Genre/style cards | 206 |
| Cards with form, arrangement, instruments, tempo, meter, rhythm refs, maqam/harmony fields | 206 each |
| Cards with conditional rules | 205 |
| Cards with 2–6 arrangement rules | 206 |
| Cards with 1–8 form sections | 206 |
| Cards with 2–10 instrument-role entries | 206 |
| Cards with `todo` | 93 |
| Cards with `verify: true` | 111 |
| Cards with a `notes` field | 0 |
| Cards with progression references | 11 |
| Cards without progression references | 195 |
| Cards without chord-vocabulary references | 51 |
| Cards with `mixes` | 5 |

The form lists contain between one and eight sections. Arrangement-rule lists contain two to six entries. Conditional rules are absent in 118 cards, present once in 77, and present twice in 11. Rhythm references occur in every card; maqam references occur at least twice per card. These are coverage counts, not proof that the referenced IDs or the musical descriptions are authoritative.

The raw meter references include `4/4` (190), `6/8` (46), `2/4` (28), `7/8` (15), `3/4` (14), `9/8` (13), `12/8` (11), and `free` (17), plus less frequent meters. One card uses `12` without a denominator. These values remain source labels; `free` and `12` are not coerced into a conventional fraction.

Nine cards have tempo values requiring review because at least one BPM bound/value is nonpositive or the typical value falls outside the declared range:
- `arabic.classical_forms.mawwal` and `arabic.classical_forms.taqsim`: all three BPM values are zero.
- `arabic.gulf.fijiri`, `arabic.levantine.ataba_mijana`, `arabic.tarab.iraqi_maqam`, `middle_east_central_asia.kurdish`, `middle_east_central_asia.azerbaijani_mugham`, and `middle_east_central_asia.persian_dastgah`: minimum BPM is zero while maximum/typical values are supplied.
- `jazz.free`: all three BPM values are zero.

Arrangement rules include natural-language performance directions (including Arabic prose), section density curves, and conditional structures. These are not yet a formal executable rule language. Instrument IDs and technique labels remain provisional; the source includes core/common/optional importance values and role labels but no canonical instrument encyclopedia mapping.

### Mapping decision

The normalized genre profile now preserves the raw tempo and meter objects, form bar map, arrangement density curve, origin, mixes, verify/notes flags, and the existing form/arrangement/conditional/instrument data. CI compares these normalized values with all 206 original card payloads. Explicit review-required flags remain on arrangement rules, conditionals, and instrument IDs. No natural-language rule is executed and no form duration is invented.


### Form duration and density-curve cross-check

A follow-up structural audit found that only 49 of 206 cards contain a non-empty `form.bars` map; 157 contain an empty map. The distribution of bar-map entry counts is 0:157, 1:13, 2:18, 3:7, 4:9, 5:2. By contrast, all 206 cards contain a `density_curve` map, with 1–6 entries. This confirms that section ordering and density hints are much more widely represented than explicit bar counts.

Six cards contain keys in `form.bars` or `arrangement.density_curve` that do not exactly match `form.sections`:
- `arabic.modern_hybrid.arab_jazz`: density key `intro_taqsim`.
- `blues.blues_rock`: density key `hook`.
- `jazz.swing`: bar and density key `head`.
- `religious_spiritual.madih`: density keys `refrain` and `verse`.
- `rnb_soul_funk.funk`: density key `hook`.

These may be aliases or legitimate sub-sections, but the source does not declare that relationship. The compiler must not silently rename them or infer bar counts from density curves.
