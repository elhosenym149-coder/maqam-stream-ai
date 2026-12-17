# MAQAM Stream AI

**A local-first musical intelligence and arrangement engine.**

MAQAM Stream AI turns a structured musical brief into an editable, multi-track MIDI arrangement. It is not a DAW and does not replace the user's DAW. Its responsibility is musical understanding, knowledge retrieval, composition decisions, arrangement planning, and export.

## Current status

**Foundation / first vertical slice in progress.** The repository starts from an empty state. The first implementation is a deterministic, testable MIDI arrangement engine; it is not represented as a trained AI model.

### First working capability
- Accept a JSON brief with tempo, meter, maqam, root note, sections, and requested roles.
- Validate the brief and resolve maqam intervals from the built-in knowledge seed.
- Generate separate melody, bass, harmony, and percussion MIDI tracks.
- Export a Standard MIDI File Type 1.
- Preserve microtonal melodic notes using MIDI pitch bend (monophonic lead track in this first slice).
- Run tests with Python's standard library.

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

No cloud account, GPU, model download, or audio upload is required.

## Architecture and roadmap
- [Project charter](docs/PROJECT_CHARTER.md)
- [Master architecture](docs/MASTER_ARCHITECTURE.md)
- [Execution roadmap](docs/EXECUTION_ROADMAP.md)
- [Musical data contract](docs/MUSICAL_DATA_CONTRACT.md)
- [Engine specifications](docs/ENGINE_SPECIFICATIONS.md)
- [Open-source research](docs/OPEN_SOURCE_RESEARCH.md)
- [Acceptance tests](docs/ACCEPTANCE_TESTS.md)
- [Decision log](docs/DECISIONS_LOG.md)

## Product boundaries
- This repository is independent from MAQAM-MIDI-AI-VST3, HUMMING-MIDI-STUDIO, Adaptive Audio, and the existing MAQAM AI application.
- Shared knowledge may be consumed through versioned import/export contracts; repositories are not merged.
- No feature is called AI unless an actual model or intelligent inference component is implemented and evaluated.
- Every generation result must be editable and traceable to its brief, knowledge version, engine version, and warnings.

## License
No project license has been selected yet. Do not assume third-party code or datasets can be redistributed until their licenses are reviewed.
