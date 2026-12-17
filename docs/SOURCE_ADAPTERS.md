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

- Each imported record yields exactly one adapter envelope.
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
