# MAQAM DAW Knowledge — Source Audit

**Source archive reviewed:** user-uploaded `maqam-daw-knowledge (1).zip`  
**Repository path:** `knowledge/source/maqam-daw-knowledge.zip` (original ZIP committed; CI validation added)  
**Audit date:** 2026-12-18  
**Status:** Uploaded source audited; repository ZIP copy pending; musical expert review remains open.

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

The uploaded ZIP was inspected and validated in this conversation. The GitHub connector available in this session can create UTF-8 text files but does not expose a binary-file upload operation or accept the mounted local file path. Therefore the archive itself still needs to be added to the planned repository path; the source-aware importer, tests, audit, and safe restore utility can be committed independently. No claim is made that the ZIP binary is already in GitHub.
