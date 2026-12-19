# Knowledge Import — MAQAM DAW source pack

## Source preservation

The original source ZIP is preserved in the repository at `knowledge/source/maqam-daw-knowledge.zip`. The archive is validated and restored by the dedicated GitHub Actions workflow.

The original MAQAM DAW Knowledge archive belongs at:

`knowledge/source/maqam-daw-knowledge.zip`

Restore the archive's internal `maqam-daw/` directory:

```bash
python tools/restore_maqam_daw_archive.py knowledge/source/maqam-daw-knowledge.zip
```

The script validates ZIP integrity, rejects unsafe archive paths, and extracts the original files to `knowledge/source/extracted/maqam-daw/`.

Install YAML support and load the source directory:

```bash
python -m pip install -e ".[knowledge]"
```

```python
from maqam_stream.knowledge_import import load_knowledge_directory

report = load_knowledge_directory("knowledge/source/extracted/maqam-daw")
print(f"Imported source items: {len(report.records)}")
for warning in report.warnings:
    print(warning)
```

## Source-aware importer behavior

The importer:
- Reads JSON and YAML/YML.
- Supports YAML multi-document streams used by genre-card files.
- Reads keyed record maps in `rhythms.*.yaml` and `maqamat.yaml`, using each map key as importer metadata while preserving the value unchanged.
- Recognizes a genre card as one record even when it contains nested lists such as `rhythms` or `instruments`.
- Preserves source field names, nested structures, and provenance metadata (`source_path`, collection, index, stable ID).
- Reports missing and duplicate IDs; it does not silently invent IDs.
- Does not rewrite or promote the source data.

## Audited source scope

See `docs/MAQAM_DAW_SOURCE_AUDIT.md` for the file inventory, counts, validator result, taxonomy coverage gap, and review boundaries. See `docs/SOURCE_REVIEW_QUEUE.md` for the nine manual notes, the unresolved rhythm symbol alphabet, and the required expert/provenance gates.

The source archive's own validator passed. This is a structural/cross-reference result, not independent musical or historical certification. TODO and verify markers remain open. Only data explicitly reviewed against the engine's versioned contracts may later become production-usable.

## Source adapter status

A common lossless adapter layer is implemented in `maqam_stream.source_adapters`:
- Classifies genre/style, rhythm, maqam/scale, harmony, arrangement, and unknown records.
- Preserves the full source payload and stable source locator metadata in each envelope.
- Keeps records without source IDs using deterministic path/collection/index envelope IDs without inventing a source ID.
- Retains unknown records rather than dropping them.
- Blocks production eligibility unless review status and structured non-placeholder provenance (source ID, locator, license) are present.
- Runs a full-inventory CI audit to ensure every imported record appears exactly once in an adapter group.

The adapter builds normalized staging profiles for all 206 genre cards, 157 rhythm patterns, and 36 maqam/scale records while preserving each original payload. The review-gated `KnowledgeIndex` indexes all 468 envelopes, blocks production lookup by default, and requires `include_research=True` for explicit research access. Its genre-profile resolver follows weighted rhythm, maqam, progression, and chord references and reports missing/blocked/ambiguous links. The MIDI generator can receive this index and use only a reviewed, traceable maqam source record that passes interval validation; otherwise it uses a starter seed with explicit warnings. Rhythm skeleton symbols and maqam degree numbering remain explicitly un-interpreted where their semantics are not established. It also keeps the full harmony parent container and expands 24 keyed chord definitions and 33 keyed progression definitions into individually addressable child envelopes with parent links. These are staging/index profiles, not yet production registries or a complete translation into executable engine schemas. Next work is to map each source family's actual nested structures and variants into versioned contracts, then perform musical and licensing review before any production promotion.
