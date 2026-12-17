# Knowledge Import — MAQAM DAW source pack

## Source preservation

The uploaded source has been audited, but its binary ZIP still needs to be uploaded to the repository. The GitHub connection available in this session supports text-file writes only and cannot transfer the mounted ZIP binary directly.

The original MAQAM DAW Knowledge archive belongs at:

`knowledge/source/maqam-daw-knowledge.zip`

After adding the original ZIP, restore its internal `maqam-daw/` directory:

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

See `docs/MAQAM_DAW_SOURCE_AUDIT.md` for the file inventory, counts, validator result, taxonomy coverage gap, and review boundaries.

The source archive's own validator passed. This is a structural/cross-reference result, not independent musical or historical certification. TODO and verify markers remain open. Only data explicitly reviewed against the engine's versioned contracts may later become production-usable.

## Next adapter work

1. Map the 206 genre cards to a versioned genre/style contract without dropping source fields.
2. Map the 157 rhythm records to the rhythm schema, preserving subdivisions, accents, variants, and any source-specific representation.
3. Map the 36 maqam/scale records to the maqam schema only after regional tuning and provenance are resolved.
4. Map harmony vocabulary and progression references to a versioned harmony contract.
5. Keep the original archive and source paths linked to every adapted record.
6. Keep unreviewed records out of production registries.
