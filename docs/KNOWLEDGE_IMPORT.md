# Knowledge Import — source-preserving adapter

The exact MAQAM DAW Knowledge archive has not yet been mounted in this repository session, so this importer does not pretend to know or rewrite its complete schema.

## Current behavior
- Recursively reads JSON and YAML/YML files.
- YAML support is optional: install with `pip install -e ".[knowledge]"`.
- Preserves each source record's original field names and nested structure.
- Adds provenance: source path, collection name, record index, and a recognized stable ID when present.
- Reports duplicate IDs and missing IDs; it does not silently invent identifiers.
- Does not modify source files.

## Next required audit
1. Obtain the actual MAQAM DAW Knowledge source archive.
2. Inventory all files and schema versions.
3. Compare actual fields against the current genre-card template.
4. Record missing fields, type conflicts, temporary IDs, and review status.
5. Build explicit adapters per collection; do not flatten or discard source fields.
6. Add round-trip fixtures from real source files before enabling migration.

## Example
```python
from maqam_stream.knowledge_import import load_knowledge_directory

report = load_knowledge_directory("path/to/MAQAM_DAW_Knowledge")
print(len(report.records))
for warning in report.warnings:
    print(warning)
```
