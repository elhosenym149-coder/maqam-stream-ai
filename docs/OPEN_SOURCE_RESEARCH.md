# Open-source research and adoption plan

Research snapshot: 17 December 2026. Verify current releases and licenses again before pinning production dependencies.

## Candidates

| Project | Useful capability | Proposed use | Caution |
|---|---|---|---|
| [MusPy](https://github.com/salu133445/muspy) | Symbolic music generation toolkit, representations, dataset I/O, evaluation, MIDI/MusicXML/ABC interoperability | Evaluate for dataset adapters, representations, and generation evaluation | Check current maintenance, dependency footprint, and code vs dataset licenses separately |
| [music21](https://github.com/cuthbertLab/music21) | Computational musicology, score analysis, theory and notation | Optional theory/score-analysis adapter; useful for Western notation and general symbolic operations | Do not assume its default theory model fully represents Arabic maqam; BSD-3-Clause code, corpus material has separate terms |
| [Mido](https://github.com/mido/mido) | MIDI message and file I/O | Candidate production MIDI adapter | Keep internal pitch cents; library serialization does not solve microtonal channel allocation |
| [Maolan](https://github.com/maolan/maolan) | Open-source Rust DAW with MIDI editing, routing and plugin hosting | Reference/integration target for future interchange and possible collaboration | Not the Stream AI engine; inspect maturity, formats and license before depending on it |
| [MidiGen](https://github.com/cainky/midigen) | Music-theory-aware MIDI creation and chord/scale abstractions | Compare API ideas and test as a possible optional helper | Validate theory assumptions, license and microtonal support before adoption |
| [symusic](https://github.com/Yikai-Liao/symusic) | Fast C++20 symbolic music toolkit with Python bindings | Candidate performance-oriented event/MIDI adapter | Build/platform complexity; not needed for first slice |

## Research sources

- MusPy documentation: https://muspy.readthedocs.io/en/latest/
- music21 project and license notes: https://pypi.org/project/music21/
- Maolan project: https://maolan.rs/
- MidiGen repository: https://github.com/cainky/midigen
- symusic repository: https://github.com/Yikai-Liao/symusic

## Decision for the first slice

Use Python standard library for the initial MIDI writer and tests. This avoids adding a dependency before the event contract and microtonal export behavior are tested. Add Mido/MusPy/music21 only behind adapters after a focused comparison and license review.

## Model strategy

Do not select a large pretrained music model yet. First build:
1. A reliable symbolic event contract.
2. A curated, licensed knowledge base.
3. Deterministic baselines and golden fixtures.
4. A measurable task where a model can improve quality.

A model's code license, weights license, training dataset rights, and output terms must each be reviewed separately.
