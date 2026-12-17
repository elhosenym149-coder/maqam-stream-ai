# Knowledge packs

This folder stores versioned, inspectable musical knowledge packs. Do not copy copyrighted datasets or third-party content here unless their license permits redistribution.

## MAQAM DAW Knowledge source

The original uploaded ZIP is committed unchanged at `source/maqam-daw-knowledge.zip`.

Restore it with:

```bash
python tools/restore_maqam_daw_archive.py knowledge/source/maqam-daw-knowledge.zip
```

The restored source files are placed under `source/extracted/maqam-daw/`. The dedicated GitHub Actions workflow validates ZIP integrity, safely extracts the archive, and checks the expected source inventory. See `docs/MAQAM_DAW_SOURCE_AUDIT.md` for the audit and `docs/KNOWLEDGE_IMPORT.md` for importer behavior.

The source archive must be retained unchanged. Its structural validator passed, but TODO/verify flags and expert-review requirements remain. Source records are not automatically production-approved.

The initial maqam seed currently lives in `src/maqam_stream/knowledge.py` as a small explicitly unreviewed prototype. Future source adapters must preserve original payloads and provenance, and production registries must continue to gate use to reviewed/approved records.
