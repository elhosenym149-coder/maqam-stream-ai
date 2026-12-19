# MAQAM DAW Source → Maqam Engine Mapping

**Status:** Research-only mapping contract. No source maqam record is production-ready.

## Field-by-field mapping

| Source field | Engine-side treatment | Current decision |
|---|---|---|
| `name.ar`, `name.en` | Display names | Preserve directly. |
| `cents` | Candidate `tuning_variants[].intervals_cents` | Preserve the source array, including its 1200-cent octave endpoint. The existing source resolver strips the endpoint only after a record passes the review/provenance gate. Do not silently alter the archive. |
| `tonic_default` | Candidate tonic metadata | Preserve as text. The arrangement contract still requires an explicit `root_midi`; values such as `E-half-flat` need a documented pitch/root convention before conversion. |
| `microtonal` | Source feature flag | Preserve only. Actual interval values and tuning variants must be validated independently. |
| `ajnas[]` | Candidate jins references | Preserve `jins` and `degree`. Do not convert one degree value into a schema `degrees[]` membership list until its meaning and numbering are confirmed. |
| `alt_upper[]` | Alternate upper-jins descriptor | Preserve separately; do not infer a melodic transition or modulation rule. |
| `notes`, `verify`, `todo` | Review evidence | Preserve verbatim and keep unresolved flags active. |

## Missing data required by the executable contract

The source file contains no `sayr`, `ghammaz`, `cadences`, or `ornaments` fields. It also does not provide a structured regional/school tuning-variant model, jins interval definitions, confidence, source locators, or license declarations for individual maqam records.

The current executable schema requires tuning variants, jins degree memberships, sayr pathways, ghammāz degree, cadences, ornaments, provenance, confidence, and review status. A source scale candidate alone cannot satisfy that contract. Do not fill missing fields with empty placeholders and then describe the result as an executable maqam.

## Audited archive snapshot

- 36 records: 19 named maqam/dastgah-style entries followed by 17 general scales.
- All 36 cent arrays end at 1200 cents.
- Cent-array lengths: 29 × 8 values, 2 × 6, 3 × 7, 2 × 9.
- 9 records are marked `microtonal: true`.
- 12 records contain `ajnas`; 3 contain `alt_upper`.
- 4 records contain explicit `verify: true` / `todo` markers: Shur, Chahargah, Homayun, and Huseyni.
- No record contains sayr, ghammāz, cadence, or ornament fields.

## Promotion checklist

1. Identify the tuning school/region and source for every variant.
2. Confirm the 1200-cent endpoint convention and root/tonic representation.
3. Define jins intervals and confirm degree numbering.
4. Research sayr, ghammāz, cadence and transition rules.
5. Define executable ornament semantics separately from ornament names.
6. Record source locators, rights/license, confidence, and reviewer approval.
7. Validate against `maqam_schema` and regression fixtures.
8. Verify the record is production-eligible in `KnowledgeIndex` before using it in an arrangement plan.
