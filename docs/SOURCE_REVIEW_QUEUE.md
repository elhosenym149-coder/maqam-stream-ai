# Source Review Queue — MAQAM DAW Knowledge

**Status:** Open; no source record is production-eligible yet.  
**Source:** Original `notes.manual.yaml`, `open-notes.md`, and full-archive CI shape audit.  
**Rule:** A TODO or a plausible interpretation is not an accepted decision. Keep raw source unchanged; promote nothing until the required evidence, expert review, and license/provenance checks exist.

## Priority review items

| ID | Area | Source finding | Required work before production |
|---|---|---|---|
| SR-01 | Rhythm notation | 157 records use skeleton/fill strings with a 10-character alphabet; 123 also contain lane-name → string maps with a different 20-character alphabet. Lane strings mix percussion and pitched parts (e.g. bass text such as `Bb`). No records contain explicit stroke/event arrays; 10 skeletons are empty/zero-step. | Obtain the notation key and lane grammar from the source author/domain experts. Define lane-specific parsers for percussion, pitched bass, and instrumental parts; document `triplet12`, `12`, and `free` meter/grid semantics; add reviewed fixtures before MIDI rendering. |
| SR-02 | Maqam intonation | The 36-record audit finds 36 cent arrays ending at 1200; 9 are marked microtonal. Four records (Shur, Chahargah, Homayun, Huseyni) carry verify/TODO flags. The source has no structured regional/school variants; Shur explicitly notes Persian koron/sori tuning. | Keep the octave endpoint explicit in source data; use the existing reviewed resolver's tested endpoint handling only after approval. Add named tuning variants with region/school, tonic interpretation, source, confidence, and expert review. Resolve all source TODOs; do not treat a single array as universal. |
| SR-03 | Maqam sayr | The 36 source records contain no `sayr`, `ghammaz`, or `cadences` fields. The current phrase grammar is generic and cannot claim source-backed maqam behavior. | Research and define source-backed sayr pathways, ghammāz landmarks, transitions, and cadence degree paths for each supported tuning variant; add provenance and expert review before connecting to melody. |
| SR-04 | Jins definitions | Only 12/36 maqam records contain `ajnas`; entries provide `jins` plus one `degree` value, not interval definitions. Three records also contain `alt_upper`. No explicit degree-numbering convention is supplied. | Build a dedicated sourced jins library with intervals, degree numbering, regional variants, and provenance. Confirm whether each source `degree` is a start degree and whether numbering is one-based before translating it to schema degree arrays. Preserve alternate-upper descriptors separately. |
| SR-05 | Ornaments | Cards use names such as tremolo, glissando, qafla, and mawwal melisma without executable definitions. | Create an ornament vocabulary with musical definition, parameters, and MIDI/audio execution behavior. |
| SR-06 | Instrument IDs | Instrument IDs in genre cards are provisional until the instrument encyclopedia is built. | Create canonical instrument IDs, aliases, families, roles, techniques, and source mappings; retain old IDs as aliases. |
| SR-07 | Missing rhythm coverage | Manual note lists: مربع، ثقيل، فاخت، دور كبير، نواخت، سماعي دارج 6/8، and an independent لونجا pattern. | Decide whether each is a distinct pattern, regional variant, or sequence; source and validate each separately. |
| SR-08 | Wasla/sequence | A sequence template is needed to arrange multiple templates into one complete work, especially Aleppine tarab/show formats. | Define a sequence schema with ordered units, transitions, duration, maqam links, and provenance. |
| SR-09 | Audio references | Genre cards name artists and works but the sample-audio linking method is undecided. | Choose licensed reference links, local audio, MIDI exemplars, or timestamped references; record rights and provenance. |
| SR-10 | Historical era | The era field is empty in the Saidi and Nubian cards. | Research and cite the era or explicitly keep it unknown; never infer dates from genre labels. |
| SR-11 | Taxonomy coverage | 54 of 260 taxonomy leaves have no corresponding genre card. | Review each leaf; create cards only with adequate source evidence or mark the leaf intentionally unpopulated. |
| SR-13 | Genre arrangement semantics | 206 cards contain form and arrangement rules, but 93 have TODO and 111 have verify flags; nine tempo records have nonpositive values. Only 49 have non-empty bar maps, six section-key mismatches need review, and free/12 meter labels remain ambiguous. Instrument IDs are provisional. | Define a typed, review-gated arrangement template with section IDs, exact bar/duration semantics, density/energy mapping, conditional rule grammar, canonical instrument IDs, and provenance. Keep natural-language descriptions non-executable until reviewed. |

## Rhythm execution contract implementation

A lossless raw-skeleton parser and separate review-gated normalized-event compiler now exist in `src/maqam_stream/rhythm_source.py`. Source symbols remain opaque (`semantic_status=unresolved`); meter/grid shape can be checked without assigning musical meaning. Only reviewed/approved normalized records can compile. Same-position/same-sound duplicates and overlapping note intervals on the same MIDI note are rejected. See `docs/RHYTHM_EXECUTION_CONTRACT.md`.

## SR-12 triage snapshot

The complete 50-link / 21-value classification is recorded in `docs/REFERENCE_TRIAGE.md`: 18 chord-quality descriptors, 23 inline progression formulas, 3 harmonic/arrangement technique descriptors, and 6 missing rhythm-pattern candidates. This is a provisional semantic classification only; no aliases or fabricated source records were added.

## Promotion gates

A record may enter production only after all applicable gates pass:

1. Source identity and locator are traceable.
2. License/permission is explicit and reviewed.
3. Musical semantics are defined for the target contract.
4. Regional/school variant is explicit where relevant.
5. A qualified reviewer approves the record.
6. Schema validation and regression fixtures pass.
7. Production lookup through `KnowledgeIndex` returns `found`, not `blocked` or `research_only`.

## Current engine impact

- Rhythm symbols remain source strings; no symbol-to-MIDI-stroke mapping is assumed.
- Maqam source cents are retained, including explicit octave endpoints; the generator uses a starter seed until a source record passes the review/provenance gate and interval validation.
- Generic phrase contour remains in place until reviewed sayr/jins/cadence data exists.
- Generic drum groove remains in place until the rhythm notation is defined and reviewed.
- Genre profiles retain provisional instrument IDs, arrangement rules, and weighted references without treating them as executable commands.

This queue supplements, but does not replace, the original manual notes and open TODO/verify markers.


## SR-12 — Weighted cross-reference gaps

The full-archive CI link audit inspected 2,014 weighted rhythm/maqam/harmony references across 206 genre cards:
- 1,964 references resolve to a source record; all are `research_only` because no source records currently pass the production gate.
- 50 references return `not_found`. This is a triage list, not proof that 50 musical records are missing: some values may be inline quality/voicing descriptors or progression labels rather than canonical IDs.

Most frequent unresolved values observed:
- Harmony: `major` (9), `minor` (9), `i-bVII-bVI-V` (5), `i-iv-V` (5), `i-bVI-bIII-bVII` (4), `i-bII` (2).
- Other harmony labels include `i`, `i-bVI`, `i-bVI-bVII`, `i-iv`, `i7`, `i7-iv7`, `ii7-V7`, `modal_vamp`, `pedal_point`, and `power_chords`.
- Rhythm examples include `boom_bap_basic`, `nu_jazz_break`, `nubian_clap`, and `rock_basic`.

Required work: classify each unresolved value as (a) an alias for a canonical source ID, (b) an inline descriptor that should not be resolved as an ID, or (c) a genuinely missing pattern/definition. Add aliases only with an explicit mapping and regression tests; create new source records only with provenance and review. The current CI prints the complete unresolved set for exact triage; no aliases are being added from naming resemblance alone.


## SR-02 to SR-04 — detailed maqam source audit

The complete 36-record, field-by-field audit is in [MAQAM_DAW_SOURCE_AUDIT.md](MAQAM_DAW_SOURCE_AUDIT.md), section 9. The key boundary is that source scale cents can be staged as tuning candidates, but the source does not provide enough information to fill the full maqam execution contract. No sayr, ghammāz, cadence, ornament, jins interval, or degree-numbering data is fabricated.


## SR-01 — detailed rhythm source audit

See [MAQAM_DAW_SOURCE_AUDIT.md](MAQAM_DAW_SOURCE_AUDIT.md), section 10, for the full field counts and lane/symbol findings. The adapter preserves `grid`, `lanes`, tempo range, notes, TODO/verify flags, feel, and swing ratio without interpreting them. CI verifies these fields against all 157 original rhythm payloads. The two symbol alphabets remain separate and unmapped.


## SR-13 — genre form and arrangement audit

See [GENRE_ARRANGEMENT_SOURCE_MAPPING.md](GENRE_ARRANGEMENT_SOURCE_MAPPING.md) for the full 206-card field audit, section/rule coverage, meter and tempo anomalies, and the source-to-engine mapping boundary. The adapter now retains the full relevant source structures; none is automatically executed.


The latest audit confirms that 157/206 cards have no explicit section bar map even though all 206 have density curves. Six cards contain bar/density keys not listed in `form.sections`; treat these as unresolved aliases/sub-sections until reviewed.
