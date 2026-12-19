# Engine architecture source record

The user supplied two files:
- `maqam-daw-knowledge.zip` — 228,820 bytes; SHA-256 `ae35b93157ad47342e842cad3b1eb6a8d4ae6cb16329c507558b6528c4651117`.
- `engine-architecture.yaml` — 29,921 UTF-8 bytes; SHA-256 `4435288ce9d72d0850311918949dc729cee4e268c5319637734acdb709a6e6bf`.

The standalone YAML is byte-for-byte identical to `maqam-daw/engine-architecture.yaml` inside the newly supplied ZIP.

The repository already contains an earlier archive at `knowledge/source/maqam-daw-knowledge.zip` (Git blob SHA `90c12d45fb6a761852b3d0f499f9f64040805a4d`). It is not byte-identical to the newly supplied archive: the current upload's Git blob SHA computed locally is `b3519b317089e49b5c5a89216eeaad0268219534`. Therefore, do not claim the new ZIP has been added to the branch or overwrite the prior archive. The new archive still requires a separate versioned binary addition and a file-by-file content diff.

The new archive is preserved as a conversation upload in this work session. The architecture review and integration plan are in [ENGINE_ARCHITECTURE_INTEGRATION.md](../../docs/ENGINE_ARCHITECTURE_INTEGRATION.md).

Source YAML version: `0.2`; source status: `design_only`. Its design direction is reviewed, but its example values are not production records and its proposed stages are not claims of existing implementation.
