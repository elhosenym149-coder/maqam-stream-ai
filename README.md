# MAQAM Stream AI

**A local-first musical intelligence and arrangement engine.**

MAQAM Stream AI turns a structured musical brief into an editable, multi-track MIDI arrangement. It is not a DAW and does not replace the user's DAW. Its responsibility is musical understanding, knowledge retrieval, composition decisions, arrangement planning, and export.

## Current status

**Foundation / first vertical slice implemented; remote test execution not yet verified.** The repository started empty. It now contains the project charter, architecture, roadmap, data contract, a deterministic MIDI arrangement prototype, a source-preserving knowledge importer, a loopback-first HTTP API, and unit/integration tests. It is not represented as a trained AI model or a finished professional arranger.

### First working capability
- Accept a JSON brief with tempo, meter, maqam, root note, sections, and requested roles.
- Validate the brief and resolve maqam intervals from the built-in knowledge seed.
- Generate separate melody, bass, harmony, and percussion MIDI tracks.
- Export a Standard MIDI File Type 1.
- Preserve microtonal melodic notes using MIDI pitch bend on a monophonic lead track, with explicit pitch-bend range setup.
- Start a local API at `127.0.0.1:8765` for future UI/DAW integration.
- Inspect JSON/YAML knowledge folders without modifying source files.

## Quick start

Requires Python 3.11+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -e .
maqam-stream generate --input examples/arab_pop_nahawand.json --output output/arab_pop_nahawand.mid
python -m unittest discover -s tests -v
```

Optional YAML support:
```bash
python -m pip install -e ".[knowledge]"
maqam-stream inspect-knowledge --path /path/to/knowledge-folder
```

Start the local API:
```bash
maqam-stream serve --host 127.0.0.1 --port 8765
```
- `GET /health`
- `POST /v1/generate` with the same JSON brief used by the CLI.

No cloud account, GPU, model download, or audio upload is required. The API is loopback-only by default and must not be exposed to a network without a separate security design.

## Architecture and roadmap
- [Project charter](docs/PROJECT_CHARTER.md)
- [Master architecture](docs/MASTER_ARCHITECTURE.md)
- [Execution roadmap](docs/EXECUTION_ROADMAP.md)
- [Musical data contract](docs/MUSICAL_DATA_CONTRACT.md)
- [Engine specifications](docs/ENGINE_SPECIFICATIONS.md)
- [Open-source research](docs/OPEN_SOURCE_RESEARCH.md)
- [Knowledge import plan](docs/KNOWLEDGE_IMPORT.md)
- [Acceptance tests](docs/ACCEPTANCE_TESTS.md)
- [Decision log](docs/DECISIONS_LOG.md)

## Product boundaries
- This repository is independent from MAQAM-MIDI-AI-VST3, HUMMING-MIDI-STUDIO, Adaptive Audio, and the existing MAQAM AI application.
- Shared knowledge may be consumed through versioned import/export contracts; repositories are not merged.
- No feature is called AI unless an actual model or intelligent inference component is implemented and evaluated.
- Every generation result must be editable and traceable to its brief, knowledge version, engine version, and warnings.

## Important limitations
- Built-in maqam intervals are starter approximations and need expert review.
- Melody generation is a simple deterministic prototype, not a complete sayr/ajnas/ghammāz-aware composer.
- Bass/harmony are scaffolds, not validated professional arrangements.
- Microtonal pitch bend currently applies to the monophonic lead only; polyphonic microtonal output needs MPE or channel-per-note allocation.
- No target-DAW audition has been recorded yet.

## License
No project license has been selected yet. Do not assume third-party code or datasets can be redistributed until their licenses are reviewed.
