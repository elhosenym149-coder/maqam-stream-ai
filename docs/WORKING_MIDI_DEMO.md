# Working MIDI demonstration

This repository now includes a repeatable end-to-end arrangement render fixture.

## Run it

From the repository root, after installing the package:

```bash
python -m pip install -e ".[knowledge]"
maqam-stream render-plan --input examples/synthetic_engine_smoke.json --output output/synthetic-engine-smoke.mid
```

The output is a Standard MIDI File Type 1 with four editable role tracks:

1. Melody — follows an explicit seven-degree synthetic test scale, a declared ascending path, a jins segment, a ghammāz landmark, and a cadence endpoint.
2. Bass — renders explicit roots and a reviewed pattern through the MPE upper-zone path.
3. Harmony — renders explicit chord intervals and a timed progression through the MPE lower-zone path.
4. Drums — renders an explicit 4/4 test pulse using the drum map supplied in the plan.

## What this proves

- The CLI can load a complete plan and write a multi-track MIDI file.
- The melody, bass, harmony, and rhythm compilers are connected in one render.
- Timing, section length, source-review flags, provenance shape, and explicit instrument/drum mappings are validated before output.
- Simultaneous microtonal harmony/bass rendering uses separate MPE member channels in the MIDI file.

GitHub Actions now runs this render as an integration smoke test and checks the resulting MIDI Type 1 header and five SMF tracks (one conductor track plus the four role tracks).

## Important musical boundary

This fixture is deliberately synthetic and exists to test software integration. Its scale, chord, bass, and rhythm data are **not** presented as an authenticated maqam, regional tuning, traditional iqa', or finished musical arrangement. It does not prove that the result sounds artistically convincing, that a particular DAW/instrument interprets MPE identically, or that the imported MAQAM DAW source archive is production-approved.

The next acceptance step is to replace individual synthetic fixture records only with traceable, musically reviewed definitions, then audition the exported MIDI in FL Studio and Cubase. Do not promote the research-only source archive records automatically.
