# Master Architecture

**Status:** Proposed architecture; the first deterministic MIDI slice is implemented separately from future AI/model layers.

## System context

```text
User prompt / voice transcript / imported reference
                    |
                    v
          Brief Understanding Layer
                    |
                    v
        Musical Intent / Score Contract
                    |
          +---------+---------+
          |                   |
          v                   v
   Knowledge Bridge     Constraint Resolver
          |                   |
          +---------+---------+
                    |
                    v
          Composition Planner
                    |
          +---------+----------+-----------+
          |                    |           |
          v                    v           v
    Rhythm Engine        Melody Engine  Harmony Engine
          |                    |           |
          +--------------------+-----------+
                               |
                               v
                     Arrangement Engine
                               |
                               v
                    Validation / QA Engine
                               |
                               v
                    MIDI / MusicXML Export
                               |
                               v
                     External DAW workflow
```

## Layers and responsibilities

### A. Interface and orchestration
Receives text, structured briefs, later voice and reference inputs. Creates jobs, reports progress, and never contains music-theory rules.

### B. Musical intent contract
A versioned, model-independent representation of tempo, meter, tonal center, maqam, section map, style traits, roles, constraints, and user overrides.

### C. Knowledge Bridge
Loads validated knowledge packs. Initial built-in seed is deliberately small. Later adapters will import the user's MAQAM DAW Knowledge files without making this repository dependent on their internal folder layout.

### D. Musical intelligence
Resolves constraints and plans composition. Initially deterministic rules and templates; later optional models can propose candidates. A validator remains authoritative for hard constraints.

### E. Generators
Independent engines for rhythm, melody, bass, harmony, ornamentation, and section variation. Each returns structured musical events rather than writing MIDI directly.

### F. Arrangement engine
Assigns roles to sections, manages density, register, energy, call/response, transitions, and instrument choices.

### G. Export and integration
Compiles events into MIDI Type 1 and later MusicXML/project interchange. DAW integration starts with reliable file export and import, not plugin hosting.

### H. Evaluation
Structural checks, music-theory checks, repeatability tests, and eventually human listening panels and reference comparisons.

## Core engineering rules

- Python is the first orchestration and symbolic-music implementation language for rapid iteration.
- Core musical events use integer ticks plus pitch in cents; MIDI export is a projection of that representation.
- Keep MIDI serialization behind an adapter so it can be replaced by Mido/MusPy if beneficial.
- Use a deterministic seed for reproducible generation.
- Knowledge packs and model manifests are versioned independently.
- No audio processing is required for the first vertical slice.
- Future model inference is an optional proposal source, not the sole authority for maqam correctness.

## Proposed repository layout

```text
docs/
  PROJECT_CHARTER.md
  MASTER_ARCHITECTURE.md
  MUSICAL_DATA_CONTRACT.md
  ENGINE_SPECIFICATIONS.md
  EXECUTION_ROADMAP.md
  OPEN_SOURCE_RESEARCH.md
  ACCEPTANCE_TESTS.md
  DECISIONS_LOG.md
knowledge/
  seed/
src/maqam_stream/
  brief.py
  knowledge.py
  events.py
  generators/
  arrangement/
  exporters/
  api/
tests/
examples/
models/
```

The initial code layout may be smaller; expand only when a real module boundary is needed.


## Current implemented Knowledge Bridge

The Knowledge Bridge now consists of:
- `knowledge_import.py`: source-preserving JSON/YAML import and archive inventory.
- `source_adapters.py`: 468 source-linked envelopes, including 206 genre, 157 rhythm, 36 maqam profiles, and 57 linked harmony children.
- `knowledge_index.py`: category/stable-ID lookup with production-only defaults, explicit research access, ambiguity reporting, and weighted genre-reference resolution.
- `knowledge_resolver.py`: reviewed-source maqam interval validation and reviewed genre tempo/meter constraints.

The MIDI generator accepts an optional index from the CLI. It uses a source maqam only when the record passes review/provenance and cents validation; otherwise it reports and uses the starter seed. Approved genre profiles can add tempo/meter warnings but do not yet rewrite the arrangement. Rhythm rendering remains the generic meter-aware starter groove because the source symbol alphabet is unresolved. The HTTP API has not yet been wired to load a user knowledge folder.


## Implemented integrated arrangement path

The opt-in `maqam_stream.arrangement` compiler coordinates reviewed maqam tuning/Sayr/cadence constraints, explicit harmony progressions, explicit bass roots/patterns, and reviewed rhythmic stroke grids into four editable MIDI tracks. The `render-plan` CLI consumes the versioned [Integrated Arrangement Plan Contract](ARRANGEMENT_PLAN_CONTRACT.md). It uses explicit drum sound mappings and exact section-duration checks. The legacy `generate` command is unchanged; source archive records remain research-only until separately adapted and reviewed.


## Engine architecture v0.2 — integrated direction

The separately supplied `engine-architecture.yaml` is byte-for-byte identical to the copy inside the newly uploaded ZIP and reviewed in [ENGINE_ARCHITECTURE_INTEGRATION.md](ENGINE_ARCHITECTURE_INTEGRATION.md). It expands the target from a deterministic event compiler into a staged, data-driven composition and arrangement system.

The target pipeline includes intent parsing, per-section/per-role source blending, structure, tonality, harmony, rhythm, melody, arranging, instrument performance, humanization, production and rendering. Cross-cutting contracts include deterministic seeds, versioned knowledge, hard/soft constraints, explainability, golden-song evaluation, and user-controlled locks/remix operations.

This is an architecture direction, not a claim that these stages already exist. The current render-plan compiler remains the stable explicit-plan backend. New orchestration must generate validated plans for it and must not silently replace the legacy `generate` path.

Before implementation, normalize the source's inconsistent source-map shapes, separate influence strength from normalized mixture weights, reconcile strictness semantics, and define field-specific master-clock precedence. The newly uploaded ZIP is not yet copied over the older repository archive: its size/hash differ. Its separate versioned binary addition and file-by-file diff remain pending. The source YAML retains its original `design_only` status.


## Engine v0.2 implementation status

See `ENGINE_V02_IMPLEMENTATION_MATRIX.md` for the stage-by-stage status, implemented contracts, remaining research gaps and production release gate. The exact design source is preserved at `../knowledge/source/engine-architecture-v0.2.yaml`.

The practical setup and usage path is documented in `ENGINE_V02_QUICKSTART.md`.
