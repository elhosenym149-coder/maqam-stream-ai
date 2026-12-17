# Knowledge packs

This folder stores versioned, inspectable musical knowledge packs. Do not copy copyrighted datasets or third-party content here unless their license permits redistribution.

## MAQAM DAW Knowledge source

The uploaded source has been audited. Add the original ZIP at `source/maqam-daw-knowledge.zip`, then restore it with:

```bash
python tools/restore_maqam_daw_archive.py knowledge/source/maqam-daw-knowledge.zip
```

The restored source files are placed under `source/extracted/maqam-daw/`. The ZIP binary still needs to be uploaded to the repository. The source audit is documented in `docs/MAQAM_DAW_SOURCE_AUDIT.md`; importer behavior is documented in `docs/KNOWLEDGE_IMPORT.md`.

The source archive must be retained unchanged. Its structural validator passed, but TODO/verify flags and expert-review requirements remain. Source records are not automatically production-approved.

The initial maqam seed currently lives in `src/maqam_stream/knowledge.py` as a small explicitly unreviewed prototype. Future source adapters must preserve original payloads and provenance, and production registries must continue to gate use to reviewed/approved records.
