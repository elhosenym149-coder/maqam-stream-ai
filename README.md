# MAQAM Stream AI

**A local-first musical intelligence and arrangement engine.**

MAQAM Stream AI turns a structured musical brief into an editable, multi-track MIDI arrangement. It is not a DAW and does not replace the user's DAW. Its responsibility is musical understanding, knowledge retrieval, composition decisions, arrangement planning, and export.

## Current status
**Foundation and first vertical slice implemented; source archive and baseline CI verified.** The repository contains the project charter, architecture, deterministic MIDI arrangement prototype, source-preserving knowledge importer, loopback-first HTTP API, starter melody/rhythm engines, and automated tests. A common source adapter classifies genre, rhythm, maqam, harmony, and arrangement records without rewriting source payloads, builds normalized staging profiles for all 206 genre cards, 157 rhythm patterns, and 36 maqam/scale records, and indexes them through a review-gated local knowledge index that can resolve weighted genre-to-rhythm/maqam/harmony references. It is not represented as a trained AI model or finished professional arranger.

### Integrated reviewed arrangement compiler

A separate opt-in `render-plan` pipeline now connects reviewed maqam tuning/Sayr/cadence data, explicit harmony progressions, explicit bass patterns and roots, and reviewed rhythmic stroke grids into four editable MIDI role tracks. It does not alter the original `generate` command or infer missing music-theory decisions.

Example:
```bash
maqam-stream render-plan --input examples/reviewed_arrangement_plan.json --output output/reviewed_arrangement.mid
```

The plan must embed explicit, structurally valid records marked `reviewed` or `approved`, with provenance and license fields. It supplies the drum sound-to-MIDI map and every melody degree/root explicitly. The current progression contracts use whole quarter-note durations, so a section must resolve to an integer number of quarter notes. Microtonal melody is preserved on its monophonic channel; microtonal chord/bass rendering is refused until MPE/per-note channel support exists.

### First working capability
- Accept a JSON brief with tempo, meter, maqam, root note, sections, and requested roles.
- Generate separate melody, bass, harmony, and percussion MIDI tracks.
- Export a Standard MIDI File Type 1.
- Preserve microtonal melodic notes using MIDI pitch bend on a monophonic lead track.
- Inspect JSON/YAML knowledge folders without modifying source files.
- Adapt imported records into source-linked envelopes and group them by knowledge family, retaining unknown records; normalize genre/rhythm/maqam profiles; expand 24 keyed chords and 33 keyed progressions; index all records with production/research access separation; connect reviewed maqam resolution to MIDI generation with a warned starter-seed fallback.

## Reproducible integrated MIDI demo

A complete synthetic integration fixture now exercises melody, bass, harmony, drums, and MPE export in one MIDI render. It is explicitly a software smoke fixture, not an authenticated maqam or traditional rhythm reference. See [Working MIDI demonstration](docs/WORKING_MIDI_DEMO.md).

```bash
maqam-stream render-plan --input examples/synthetic_engine_smoke.json --output output/synthetic-engine-smoke.mid
```

## Quick start
Requires Python 3.11+.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -e .
maqam-stream generate --input examples/arab_pop_nahawand.json --output output/arab_pop_nahawand.mid
# Optional: supply an extracted source folder; only reviewed/traceable source maqamat can override starter seeds
maqam-stream generate --input examples/arab_pop_nahawand.json --output output/arab_pop_nahawand.mid --knowledge-path knowledge/source/extracted/maqam-daw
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
- `POST /v1/render-plan` with a JSON document following [the integrated arrangement plan contract](docs/ARRANGEMENT_PLAN_CONTRACT.md).

## Architecture and knowledge
- [Project charter](docs/PROJECT_CHARTER.md)
- [Master architecture](docs/MASTER_ARCHITECTURE.md)
- [Integrated arrangement plan contract](docs/ARRANGEMENT_PLAN_CONTRACT.md)
- [Execution roadmap](docs/EXECUTION_ROADMAP.md)
- [Musical data contract](docs/MUSICAL_DATA_CONTRACT.md)
- [Source knowledge adapters](docs/SOURCE_ADAPTERS.md)
- [Source review queue](docs/SOURCE_REVIEW_QUEUE.md)
- [Knowledge import plan](docs/KNOWLEDGE_IMPORT.md)
- [Implementation status](docs/IMPLEMENTATION_STATUS.md)

## Product boundaries
- This repository is independent from MAQAM-MIDI-AI-VST3, HUMMING-MIDI-STUDIO, Adaptive Audio, and the existing MAQAM AI application.
- Shared knowledge may be consumed through versioned import/export contracts; repositories are not merged.
- No feature is called AI unless an actual model or intelligent inference component is implemented and evaluated.
- Every generation result must be editable and traceable to its brief, knowledge version, engine version, and warnings.

## Important limitations
- The integrated `render-plan` path is opt-in and requires manually reviewed records; it is not yet an automatic source-to-arrangement translator.
- Jins segments can be used as explicit degree constraints; automatic jins transitions, ghammāz development, ornament realization, and expert sayr generation are not claimed.
- The source archive has been structurally audited, not musically certified.
- Unreviewed or incomplete-provenance records remain research inputs and are blocked from production eligibility.
- Built-in maqam intervals are starter approximations; melody is not yet based on source-backed sayr/ajnas/ghammāz.
- The drum engine is a generic starter groove, not a library of expert-validated named iqa'at.
- The legacy `generate` command still uses bass/harmony scaffolds; the opt-in `render-plan` path compiles explicit reviewed progressions/patterns. Simultaneous independent microtonal notes need MPE/channel allocation.
- No target-DAW audition has been recorded yet.

## License
No project license has been selected yet. Do not assume third-party code or datasets can be redistributed until their licenses are reviewed.
