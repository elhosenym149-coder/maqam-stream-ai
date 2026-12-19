# Engine v0.2 quickstart

The current engine is a reviewed-source MIDI composition pipeline. It does not yet turn arbitrary free text directly into a finished audio mix.

## 1. Load a versioned ZIP knowledge pack

The archive importer reads the ZIP without extracting it, rejects unsafe member paths, and preserves both the archive hash and each source member hash:

```python
from maqam_stream.knowledge_index import KnowledgeIndex

index = KnowledgeIndex.from_archive("path/to/maqam-daw-knowledge-v2.zip")
print(index.archive_sha256)
print(index.import_warnings)
```

For an already-extracted directory, the existing loader remains available:

```python
from maqam_stream.knowledge_import import load_knowledge_directory

report = load_knowledge_directory("knowledge/maqam-daw")
index = KnowledgeIndex(report.records)
```

Keep importer warnings and source hashes. Do not discard unknown records or promote research-only entries.

## 2. Describe intent and build the default source map

```python
from maqam_stream.orchestration import (
    SongBrief,
    build_source_map_from_brief_styles,
)

brief = SongBrief(
    title="Example",
    styles=("arabic.pop", "afro.pop"),
    roles=("drums", "bass", "harmony", "melody"),
    sections=("intro", "verse", "chorus", "outro"),
    seed=2026,
    knowledge_version="your-knowledge-version",
    style_weights={"arabic.pop": 0.7, "afro.pop": 0.3},
    mood=("warm", "uplifting"),
    tempo_preference=(96, 108),
    tonic="D",
    maqam="rast",
)

source_map = build_source_map_from_brief_styles(brief)
```

The helper is opt-in and marks choices research-only by default. Replace IDs with actual stable IDs from the loaded index. Use per-section overrides when the role mix changes across the song.

## 3. Start a validated session

```python
from maqam_stream.engine import start_session

session = start_session(
    brief,
    source_map,
    index,
    require_production=True,
)
```

Production mode stops if any style/scale is unreviewed, missing or incompatible. Use research mode only when you explicitly want to inspect unreviewed source material.

## 4. Run a deterministic stage and keep history

```python
from maqam_stream.engine import run_engine_stage, undo_session, redo_session

session = run_engine_stage(
    session,
    "melody",
    my_melody_transform,
    scope="verse.melody",
    reroll_index=0,
)
session = undo_session(session, index)
session = redo_session(session, index)
```

A different reroll index creates a different deterministic take. Committing after undo creates a new branch rather than deleting the old take.

## 5. Save and restore the complete project

```python
from maqam_stream.project_io import save_project, load_project

save_project(session, "Example.project.json")
session = load_project("Example.project.json", index)
```

Restoring rechecks every saved branch against the current knowledge index and blend rules.

## 6. Render an explicit reviewed arrangement plan

See ARRANGEMENT_PLAN_CONTRACT.md for the complete plan schema.

```python
from maqam_stream.session_renderer import render_session_to_midi

session, render_result = render_session_to_midi(
    session,
    reviewed_arrangement_plan,
    "Example.mid",
)
```

The renderer currently uses one global meter. It refuses section-specific meter changes until the MIDI compiler supports them. The plan must contain explicit reviewed maqam, chord, progression, bass and rhythm records plus explicit melody events and drum-note mapping.

## Important boundary

The generic melody contour generator, role arranger and source scale compiler are usable building blocks, but the full source-conditioned maqam grammar, Roman-numeral harmony inference, raw rhythm-glyph translation, automatic library-patch selection, production DSP and audio stems are not complete. See ENGINE_V02_IMPLEMENTATION_MATRIX.md.
