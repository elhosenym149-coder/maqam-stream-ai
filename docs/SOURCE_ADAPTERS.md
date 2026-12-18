# Source Knowledge Adapters

## Purpose
The MAQAM DAW archive is a source library, not a production-ready engine database. The adapter layer creates a common, source-linked envelope for genre/style, rhythm/iqa', maqam/scale, harmony, and arrangement/orchestration knowledge.

## Non-destructive rule
- The complete original record is copied into `source_payload`; source keys and nested values are not renamed or flattened.
- Every envelope carries source path, collection, source index, and source stable ID when present.
- Records without stable IDs receive a deterministic path/collection/index envelope ID. No source ID is invented.
- Unknown records remain in the `unknown` group.
- Classification is metadata, not proof of musical correctness.

## Production gate
A record is production-eligible only when its status is explicitly `reviewed` or `approved` and structured provenance contains non-placeholder source ID, locator, and license values. This conservative software gate does not certify musical correctness or legal rights.

## Current boundary
The adapter does not yet translate every archive-specific rhythm, maqam, chord, progression, or arrangement representation into executable event contracts. That requires category-specific schema mapping and musical review. It does not infer missing maqam intervals, rhythmic strokes, chord voicings, instrument roles, or section structure.

## API
- `adapt_record(KnowledgeRecord)` adapts one source record.
- `adapt_records(iterable)` adapts all records without filtering.
- `group_by_category(iterable)` returns all six groups, including `unknown`.


## Acceptance checklist

- Every top-level source record remains represented once; the 57 nested harmony definitions are additional linked child envelopes.
- The envelope retains source path, collection, index, and original stable ID when present.
- Nested source fields remain intact in the copied payload.
- Unknown categories remain queryable in the unknown bucket.
- Unreviewed, placeholder-provenance, and incomplete-provenance records remain blocked from production.
- Classification and grouping do not change the source archive or importer output.
- Adapter behavior is covered by `tests/test_source_adapters.py`.


## Classification precedence

Explicit source IDs, collection names, and file-family paths take priority over generic nested fields. This matters because a genre/style card may contain arrangement sections; the presence of a `sections` field alone must not turn the whole genre card into an arrangement record. The archive CI reports per-family counts so classification errors are visible during review.


## Nested harmony expansion

The source `harmony.yaml` file stores its vocabulary as keyed dictionaries. The adapter keeps the complete parent container and also creates individually addressable child envelopes for every chord and progression. Each child keeps the source key as its stable ID, retains its original payload, and points back to the parent envelope. The current audited source contains 24 chord definitions and 33 progression definitions.


## Source-specific profile mappings

The current adapter also builds conservative normalized profiles while retaining the full original payload:

- **Genre/style cards (206):** bilingual names and aliases, taxonomy links, BPM range/typical tempo, feel/swing, meter choices, weighted rhythm and maqam references, harmony vocabulary references, instrument roles/techniques, form sections, arrangement rules, conditionals, production, blend constraints, references, and TODO fields.
- **Rhythm patterns (157):** bilingual names, parsed meter numerator/denominator when the source meter is parseable, steps per bar, original skeleton, fill variants, and tempo bounds. The D/T/k/dot skeleton is not converted into executable strokes because its full alphabet semantics have not been validated.
- **Maqam/scale records (36):** bilingual names, original cent list, octave-endpoint flag, ajnas and alternate upper ajnas, default tonic, and microtonal flag. Source degree numbering is preserved and flagged for review rather than guessed.
- **Harmony:** the original parent library plus 24 chord and 33 progression child definitions with parent links.

These profiles are versioned staging contracts, not production registries. All 468 envelopes remain blocked from production until review status and traceable non-placeholder provenance are present.


## Normalized staging profiles

- Genre/style: bilingual names, taxonomy, BPM bounds/typical tempo, feel/swing, meters, weighted rhythm and maqam references, harmony references, instruments, form, arrangement rules, conditionals, production, blend, references, and TODO fields.
- Rhythm: bilingual names, parseable meter numerator/denominator, steps per bar, source skeleton, fill variants, and tempo bounds. The D/T/k/dot alphabet remains un-interpreted until validated.
- Maqam: bilingual names, source cent array, octave-endpoint flag, ajnas/alternate upper ajnas, tonic and microtonal flag. Source degree numbering remains explicit and unconverted.
- Harmony: complete parent library plus individually addressable chord/progression children linked to that parent.

All profiles are staging data. They preserve the original payload and do not bypass the review/provenance/license production gate.


## Review-gated knowledge index

`maqam_stream.knowledge_index.KnowledgeIndex` indexes the 468 source-linked envelopes without making research records available to production by default.
- `lookup(category, source_stable_id)` returns `blocked` for unreviewed or incomplete-provenance records.
- `lookup(..., include_research=True)` explicitly returns a `research_only` result.
- `records`, `list_records()`, and `search()` expose production-eligible records only by default.
- `research_records`, `list_records(include_research=True)`, and `search(..., include_research=True)` are explicit research paths.
- Exact envelope-ID lookup also enforces the same gate.
- Duplicate source IDs within a category return an `ambiguous` result rather than choosing silently.

The complete archive currently indexes 468 research records and zero production records. This is expected until human review and provenance/license checks are completed.


## Weighted genre reference graph

`KnowledgeIndex.resolve_genre_profile(genre_id, include_research=True)` resolves the weighted references declared by a genre card:
- rhythm pattern references,
- maqam/scale references,
- harmony progression references,
- chord vocabulary references.

Each link retains its source field and optional weight, plus a normal `KnowledgeResolution` status (`found`, `research_only`, `blocked`, `ambiguous`, or `not_found`). A real source-card CI check resolves the Muwashshah profile's 14 weighted links; all 14 currently resolve as `research_only`, not production-ready. Missing or ambiguous references remain visible as warnings.


## Generator-facing maqam resolver

`resolve_maqam(maqam_id, knowledge_index)` is connected to the MIDI generator as an optional source-aware resolver:
- A source maqam is used only when the knowledge index marks it production-eligible.
- The source cent list must pass engine-safe checks (integer values, starts at zero, strictly ascending, below 1200 cents).
- An explicit octave endpoint of 1200 cents is removed from the executable interval list only when the source profile marks that endpoint as present.
- Unreviewed, incomplete-provenance, ambiguous, missing, or invalid source records fall back to the built-in starter seed with warnings; they are never silently promoted.
- CLI generation accepts optional `--knowledge-path` pointing to an already extracted knowledge directory.

The current archive has zero production-eligible maqam records, so it correctly uses starter seeds and reports the reason. Rhythm/genre renderers are still separate future work.


## Harmony registry

`maqam_stream.harmony_registry.load_harmony_records(path)` loads explicit JSON chord/progression definitions, validates them, and exposes separate research and production collections. It rejects duplicate IDs. It does not ingest source YAML directly or auto-promote MAQAM DAW records.

## Harmony execution boundary

The new `maqam_stream.harmony_schema` and `maqam_stream.harmony` modules define explicit interval-cents chord records and progressions made from stable chord IDs. The compiler supports inversion and deterministic timing, with provenance/review gates. It does not yet translate the MAQAM DAW `harmony.yaml` child payloads into these executable records: those source definitions remain losslessly preserved and research-only until their exact interval/voicing fields and musical semantics are audited. Roman-numeral and descriptor references are not parsed as aliases. MIDI rendering currently refuses microtonal chord voicings until independent per-note pitch channels/MPE are available.

## Generator integration boundary

The MIDI generator now reads approved genre profiles only as tempo/meter constraints and reports out-of-range requests; it does not automatically change the requested tempo or meter. It reads reviewed maqam cent arrays only after interval validation. Both are optional and currently require `--knowledge-path` in the CLI. The HTTP API and rhythm renderer are not yet connected to the external source index.


## Harmony source profile v1.1

- Keyed chord records expose bilingual names, the untouched source semitone array, and a candidate cents array only when the array is structurally valid. The candidate remains review-required and research-only.
- Keyed progression records preserve each raw `bars` unit and lexically split supported Roman-numeral-like tokens into accidental, degree, raw quality/extension suffix, and optional repeat count.
- The parser is lexical only. It does not resolve scale degrees, chord qualities, key centers, chord IDs, measure lengths, or MIDI events.
- Original `todo`, `verify`, `notes`, and full source payloads remain present. Unknown notation is retained with unresolved status.
