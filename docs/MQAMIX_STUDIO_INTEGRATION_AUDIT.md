# MQAMIX Studio — Integration Audit & Build Contract

## Purpose
Turn the supplied MQAMIX Studio Design Pack v2 into a real local-first music workstation. This is a distinct product surface from the existing MAQAM Stream Sound Lab. The Sound Lab is a soundfont/MIDI audition component and may be embedded as a sound-preview subsystem; it is not the complete DAW.

## Source-of-truth design reviewed
- `README.md`: 10 screen design, icon system, views/dock, standalone/DAW modes.
- `docs/01-DESIGN-SPEC.md`: graphite UI, maqam gold, MIDI purple, stable instrument-family colors, Arabic RTL shell, LTR musical timelines, learning mode, sample browser, curves and maqam brush.
- `docs/02-INTEGRATION-MAP.md`: `window.MqaBridge` contract and data-action inventory.
- `docs/03-NEXT-CHAT-PROMPT.md`: integration requirements and user hardware constraints.
- Screen files: index, studio, keys, samples, lines, stems, convert, generate, learn, connect.

## Current implementation facts
The design pack is a front-end prototype. Its README explicitly says the bridge functions are placeholders, most waveform/note/analysis data are generated demo data, and the only described playable sound is a simple WebAudio keyboard in the Keys screen. Therefore the prototype cannot be presented as a finished DAW.
The existing repository contains a separate MAQAM Stream Sound Lab with a browser SoundFont/MIDI preview and optional LiveSynth setup. That can provide a useful preview backend, but it does not implement multitrack recording, editing, mixing, stem separation, audio-to-MIDI, full song generation, or DAW synchronization.

## Required product architecture
1. **Desktop host**: Windows-first Tauri desktop shell; local loopback API for worker processes; no mandatory cloud account.
2. **Audio engine**: low-latency audio device selection, transport clock, metronome, monitoring, mixer graph, track routing, sample playback, MIDI output. Use a proven native audio/MIDI backend; do not pretend WebAudio-only playback is a DAW-grade engine.
3. **Project/session model**: persistent project file, tempo/time signature, markers/sections, tracks, clips, automation, instrument/plugin references, undo/redo, autosave, crash recovery.
4. **MIDI editor**: piano roll, quantize, velocity, note expression, pitch-bend lanes, microtonal cents and per-track tuning.
5. **Maqam engine**: reviewed cents tables, tuning/root mapping, maqam-aware snapping, phrase/cadence and ornament constraints. Never label synthetic fixtures as authentic traditional patterns.
6. **Sound library**: SoundFont/SF2/SF3/DLS sampler adapter, local sample browser/indexer, non-destructive virtual collections, 16-pad sampler, preview, stretch/transpose, duplicate detection.
7. **AI workers (optional)**: separate adapters for stem separation, audio-to-MIDI, vocal/humming-to-MIDI, LiveSynth timbre rendering, and arrangement generation. Heavy models are opt-in, lazy-downloaded, and CPU-safe where possible.
8. **DAW interoperability**: export MIDI/WAV/stems/project interchange first; virtual MIDI and folder watch next; VST3 bridge only after host protocol and real host tests. Do not claim arbitrary DAW synchronization until tested per host.
9. **Learning/memory**: review-gated knowledge tree with accept/reject/merge, provenance, confidence, versioning, rollback and local-first privacy.
10. **Installer**: bundle UI and runtime, offer optional AI components, explain download sizes, install prerequisites, logs, repair/uninstall, and validate actual Windows install.

## Feature gap register
| Area | Design requirement | Current state in repository | Missing work |
|---|---|---|---|
| Main shell | 10 screens, shared RTL shell | Sound Lab only | Desktop shell and screen routing |
| Studio | Multitrack timeline, sections, clips, mixer, views dock | Not implemented | Audio/MIDI session engine and editor |
| Keys | Piano roll, maqam, quarter tones, chords | Not implemented as full editor | Editable MIDI piano roll and tuning |
| Samples | Local scan, filters, sound map, sampler pads, safe organizer | Not implemented | File indexer, waveform, sampler and metadata pipeline |
| Lines/maqam brush | Level/tune/pitch lanes, drawing to maqam MIDI + pitch bend | Design prototype only | Automation model and verified MIDI export engine |
| Stems | 4-stem/advanced/instrument-aware separation | Not implemented | Model adapters, progress, audio audition |
| Audio/voice to MIDI | Polyphonic and monophonic conversion | Not implemented | Transcription model, confidence and correction UX |
| Song generation | Structured multi-track arrangement | Existing deterministic MIDI foundation only | Complete arrangement engine, instrument patterns, style/maqam constraints |
| Learning | Similarity map, knowledge tree, review queue | Knowledge import foundation only | Feature extraction, provenance, review and merge UI |
| DAW connection | standalone + arbitrary DAW | Sound Lab local browser only | Host detection, MIDI routing, VST3 bridge and per-host tests |
| Installer | full studio installer | Sound Lab installer exists | New product identity, full app/runtime/model packaging |

## Build order (vertical slices, not mock screens)
- P0: Desktop shell, persistent project/session, audio device and transport, MIDI tracks, soundfont instrument playback, import/export, installer.
- P1: Piano roll, clips/sections, mixer/routing, undo/redo/autosave.
- P2: Sample browser and sampler with safe virtual organization.
- P3: Maqam-aware MIDI and curves with exact cents/pitch-bend export.
- P4: Song arrangement compiler connected to reviewed knowledge and instrument patterns.
- P5: Stem separation and audio/voice-to-MIDI model adapters.
- P6: Learning mode and review-gated knowledge consolidation.
- P7: DAW interoperability (folder exchange and virtual MIDI, then VST3 host bridge).

## Non-negotiable safety and quality rules
- Never move or rename user sample files by default. Organize virtually. Copy/move only after explicit confirmation and backup.
- Model downloads are optional and lazy; never silently download multi-GB weights.
- Keep source recordings local unless the user explicitly opts in to a remote service.
- Show confidence and allow manual override for detected maqam, rhythm, instrument and structure.
- Separate implemented, compiled, automated-tested, device-tested and musically-listened states in release notes.
- Keep this work on a feature branch. Do not merge to main or the existing knowledge branch without explicit approval.
