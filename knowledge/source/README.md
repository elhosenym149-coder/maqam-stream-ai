# MAQAM DAW original source archive

The original user-provided ZIP is preserved unchanged at:

`knowledge/source/maqam-daw-knowledge.zip`

The archive is validated and extracted by the `MAQAM DAW source archive validation` GitHub Actions workflow.

To restore it locally:

```bash
python tools/restore_maqam_daw_archive.py knowledge/source/maqam-daw-knowledge.zip
```

The script validates ZIP integrity, rejects unsafe archive paths, and extracts the original files to `knowledge/source/extracted/`. Work from the extracted copy; do not edit or overwrite the original source.
