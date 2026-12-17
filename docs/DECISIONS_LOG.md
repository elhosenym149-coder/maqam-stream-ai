# Decisions Log

| ID | Decision | Status | Rationale |
|---|---|---|---|
| D-001 | MAQAM Stream AI is a musical intelligence, composition, and arrangement engine, not a DAW | Accepted | It produces editable outputs for external DAWs |
| D-002 | Keep this repository independent from MAQAM-MIDI-AI-VST3, HMS, Adaptive Audio, and MAQAM AI app | Accepted | Prevent architecture and dependency collisions |
| D-003 | Local-first; cloud/model use optional and explicit | Accepted | Privacy, cost, and offline capability |
| D-004 | Keep knowledge separate from model weights | Accepted | Knowledge must remain inspectable, portable, and replaceable |
| D-005 | Internal pitch representation preserves cents, not only MIDI note numbers | Accepted | Arabic maqam and microtonal integrity |
| D-006 | First implementation uses deterministic generation before selecting a large model | Accepted | Establish measurable baseline and working end-to-end pipeline |
| D-007 | Python standard library MIDI writer for first vertical slice | Accepted provisionally | Avoid dependency lock-in while proving pitch-bend behavior |
| D-008 | MPE/channel-per-note support is a later exporter capability | Proposed | Needed for simultaneous independent microtonal notes |
| D-009 | Import MAQAM DAW Knowledge through a versioned adapter | Accepted direction; source audit pending | Avoid hard dependency on source file layout |

Discussed ideas are not accepted decisions unless listed as Accepted here.
