# MAQAM DAW original source archive

Upload the original user-provided ZIP here as `maqam-daw-knowledge.zip` before merging the source-import pull request. The importer, audit report, and restore utility are already prepared on the `knowledge/import-maqam-daw-source` branch.

After the ZIP is present, restore it with:

```bash
python tools/restore_maqam_daw_archive.py knowledge/source/maqam-daw-knowledge.zip
```

Keep this archive unchanged. Work from the extracted copy; do not edit or overwrite the original source.