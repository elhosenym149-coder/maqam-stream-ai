# MAQAM Stream AI — Master Execution Plan

**Plan version:** 1.0  
**Date:** 2026-12-22  
**Working branch:** `feature/engine-completion-master-plan`  
**Base branch:** `knowledge/import-maqam-daw-source`  
**Repository:** `elhosenym149-coder/maqam-stream-ai`  
**Status:** Active master plan; implementation and verification are tracked separately.

## 1. Product goal

Complete MAQAM Stream AI as a local-first musical intelligence and arrangement engine that converts a structured brief and approved musical knowledge into explainable, editable, multi-track musical arrangements and exports. It is not the DAW itself. MQAMIX Studio will later be the full workstation interface built on top of this engine.

The engine must support Arabic maqam and rhythm systems without inventing missing musical semantics, preserve microtonal information, and produce arrangements that can be inspected and auditioned in real DAWs.

## 2. Non-negotiable operating rules

1. Keep all work on feature branches. Do not merge into `main`, the knowledge branch, or another PR without explicit owner approval.
2. Preserve the original knowledge archive byte-for-byte and retain provenance, source locators, license status, confidence, review state, and unresolved fields.
3. Never turn a research-only or ambiguous record into production data by assumption.
4. Do not guess rhythm glyph meanings, maqam degree numbering, jins intervals, chord qualities, progression durations, instrument mappings, or missing section lengths.
5. Microtonal polyphony must fail closed until per-note pitch control is isolated and verified. Never silently quantize cents to semitones.
6. Keep the existing legacy `generate` behavior stable unless a separately tested migration is justified.
7. A passing schema/parser/unit test is not proof of musical correctness. Keep implementation, automated verification, expert review, DAW audition, and release readiness as separate statuses.
8. Keep heavyweight AI models optional, local-first where practical, lazy-downloaded, license-reviewed, and benchmarked against deterministic fallbacks.
9. Never move or rename user audio/sample files by default. Index and organize virtually; destructive file operations require explicit confirmation and backup.
10. Update this plan, the execution roadmap, and completion ledger together whenever a workstream changes status.

## 3. Current baseline — do not overstate

The repository currently has:
- A source-preserving knowledge importer and review-gated index.
- Staging coverage reported for 206 genre cards, 157 rhythm records, 36 maqam/scale records, 24 chord candidates, and 33 progression profiles.
- 468 adapted source envelopes, currently research-only; production-eligible source count is zero.
- An opt-in arrangement-plan compiler that can render four editable MIDI role tracks from explicit reviewed definitions.
- A local API foundation and CLI.
- A separate Sound Lab slice for local MIDI/SoundFont audition; it is not a multitrack DAW or a complete sound engine.
- Draft PRs #1 (knowledge import), #2 (Sound Lab), and #3 (MQAMIX design audit). None is authorization to merge.

Known gaps include unresolved rhythm notation, incomplete maqam/jins/sayr/cadence data, symbolic harmony formulas, incomplete genre-rule execution, instrument ontology, style intelligence, AI evaluation, persistent projects, editing UI, DAW audition, and production release validation.

**Baseline revalidation is required:** run the complete workflows against the actual current branch head before relying on historical CI results. Historical workflow success does not prove the current head.

## 4. Delivery phases and exit gates

### Phase 0 — Repository and baseline verification
**Work**
- Confirm branch heads, PR bases, workflow definitions, dependency versions, and working tree.
- Run unit/MIDI CI and source-archive/integrity CI on the exact implementation base.
- Reconcile README, execution roadmap, and completion ledger with observed code and workflow evidence.
- Record current test count, artifacts, warnings, and exact commit SHA.

**Exit gate**
- Both baseline workflows pass on the recorded commit, or failures are documented and fixed before feature work.
- No branch or PR is merged as part of this phase.

### Phase 1 — Musical event model and round-trip
**Work**
- Complete versioned event types for notes, rests, ties, durations, rational beat positions, articulation, ornaments, phrase boundaries, velocity, controllers, cents offsets, pitch bend, and provenance.
- Define explicit serialization and migration behavior.
- Add strict validation for invalid ranges, overlaps where forbidden, missing references, and unsupported expression.
- Preserve existing event contracts and compatibility.

**Exit gate**
- JSON/event round-trip tests pass.
- Negative tests reject malformed/ambiguous input.
- MIDI render inspection verifies ticks, durations, channels, pitch bend, and reset behavior.

### Phase 2 — Source semantics and evidence registry
**Work**
- Create a source-evidence register for every unresolved domain: rhythm, maqam, harmony, genre, instruments, taxonomy, and references.
- Classify each unresolved item as explicit source data, alias, inline descriptor, missing definition, or external-review dependency.
- Track citation/source locator, author/source identity, license, confidence, reviewer, and decision.
- Research the 54 uncovered taxonomy leaves and 50 unresolved weighted links without fabricating records.

**Exit gate**
- Every promoted definition has traceable evidence, compatible license, explicit schema mapping, and review decision.
- Unknowns remain visible and blocked.

### Phase 3 — Rhythm engine
**Work**
- Keep skeleton, fill, and lane grammars separate; do not apply a global glyph map.
- Obtain or document the source notation key where available.
- Build parsers for explicit reviewed stroke events and lane-specific pitched/percussion events.
- Support meter, subdivision, swing, accents, velocity, duration, articulation, fills, repeats, and rational beat positions.
- Add named-cycle fixtures only when source semantics are confirmed.

**Exit gate**
- Reviewed rhythm fixtures compile deterministically to MIDI.
- Meter/grid boundaries, repeats, fills, and lane mappings pass positive and negative tests.
- No unreviewed source rhythm is executable.

### Phase 4 — Maqam and tuning engine
**Work**
- Model tonic/root, cents arrays, octave endpoints, regional/school variants, jins intervals and degree numbering, alternate upper jins, sayr paths, ghammāz landmarks, cadences, transitions, and ornaments.
- Separate tuning definitions from melodic behavior.
- Add maqam-aware note snapping, phrase constraints, and transposition.
- Keep starter approximations clearly labelled and never call them source-certified.

**Exit gate**
- Every production maqam variant is source-backed and expert-reviewed.
- Cents, octave mapping, transposition, and cadence tests pass.
- Unresolved jins/degree conventions remain blocked.

### Phase 5 — Harmony, progression, and bass
**Work**
- Review the 24 chord candidates and 33 progression profiles against original source context.
- Define chord vocabulary, interval semantics, inversions, voicings, extensions, maqam compatibility, formula grammar, repeat semantics, and duration units only where supported.
- Connect bass roles, roots, patterns, voice-leading, and harmonic constraints through explicit contracts.
- Implement per-note pitch isolation for microtonal chords/bass using MPE or another verified channel-per-note design.

**Exit gate**
- Reviewed chord/progression/bass fixtures compile reproducibly.
- No inferred root, chord quality, pitch, or duration is introduced.
- Simultaneous microtonal notes pass channel allocation, overlap, reset, exhaustion, and receiver compatibility tests; otherwise output is rejected.

### Phase 6 — Melody and expressive phrase engine
**Work**
- Replace generic contour-only behavior with reviewed phrase grammar.
- Support phrase boundaries, motif development, repetition/variation, call-response, register, articulation, ornaments, cadence targeting, and maqam path constraints.
- Expose deterministic seed and explainable decisions.
- Keep generated proposals editable.

**Exit gate**
- Golden phrase fixtures pass structural constraints.
- Expert musical review confirms representative outputs; synthetic fixtures remain labelled synthetic.
- No claim of expert composition without review.

### Phase 7 — Genre and arrangement compiler
**Work**
- Compile typed genre rules, form sections, roles, density curves, transitions, conditionals, and instrumentation into the arrangement-plan contract.
- Handle missing bar maps, section-key mismatches, and nonpositive tempo values explicitly; never infer section lengths silently.
- Add explainable conflict resolution and warnings.
- Connect reviewed rhythm, maqam, harmony, bass, and instrument-role definitions into full arrangements.

**Exit gate**
- Reviewed arrangement fixtures cover contrasting forms and styles.
- All generated sections resolve to explicit durations and role assignments.
- Four or more editable tracks are validated for timing, section boundaries, and provenance.

### Phase 8 — Instrument ontology and sound assignment
**Work**
- Define canonical instrument/family/role/technique/alias records.
- Map roles to GM programs, SoundFonts, local sample libraries, and user-installed instruments with explicit confidence and provenance.
- Keep articulation/technique mapping separate from instrument identity.
- Build a non-destructive local library index and virtual collections.

**Exit gate**
- Instrument assignments are explainable and overridable.
- Missing instruments produce clear fallbacks, not silent substitution.
- User files remain untouched.

### Phase 9 — Style intelligence
**Work**
- Define typed style traits and weighted constraints.
- Add style blend compatibility, conflict detection, role/density/instrumentation constraints, and explainable ranking.
- Build deterministic fixtures for contrasting and blended styles.

**Exit gate**
- Style decisions are reproducible and explainable.
- Conflicts and unsupported constraints are surfaced.
- No natural-language source rule is executed without an explicit reviewed mapping.

### Phase 10 — Optional AI proposal layer
**Work**
- Define each AI task separately: audio feature extraction, stem separation, audio-to-MIDI, humming/vocal-to-MIDI, timbre rendering, arrangement proposals.
- Evaluate local models, CPU/GPU requirements, memory, latency, licenses, model/dataset provenance, and offline behavior.
- Benchmark against deterministic baselines; lazy-download weights only after clear user consent.
- Keep model adapters isolated from the deterministic core.

**Exit gate**
- Every model has a documented benchmark, license/provenance record, hardware profile, privacy boundary, confidence behavior, and fallback.
- AI suggestions remain editable and cannot bypass knowledge review gates.

### Phase 11 — API, jobs, and persistent projects
**Work**
- Version API contracts and validation errors.
- Add persistent project/session format, autosave, recovery, job states, cancellation, progress, resource limits, and safe path handling.
- Support offline operation and local loopback security.
- Add project migration and backup/restore tests.

**Exit gate**
- A project can be created, saved, reopened, migrated, and recovered without data loss.
- Long jobs can report progress, cancel safely, and recover from errors.
- API and CLI produce consistent results.

### Phase 12 — Engine UI and Sound Lab integration
**Work**
- Connect Sound Lab as an audition subsystem, not as the entire studio.
- Add editable arrangement preview, track/section list, instrument assignment, warning/provenance display, and render/export controls.
- Ensure all controls call real engine/API actions; remove demo data and placeholder bridge calls from production paths.

**Exit gate**
- A user can enter a brief, render an arrangement, inspect tracks, audition audio, revise inputs, and export a real MIDI artifact.
- Offline workflow passes on Windows.
- UI never reports success for a failed or unfinished job.

### Phase 13 — DAW interoperability
**Work**
- Validate MIDI Type 1 import/export in FL Studio and Cubase AI 16.
- Verify tempo, meter, track names, channels, note timing, pitch bend, and microtonal receiver behavior.
- Add virtual MIDI/folder exchange only after reliable tests.
- Add host-specific plugin/VST bridge only after protocol design and real host tests.

**Exit gate**
- Each claimed DAW integration has reproducible host-specific evidence.
- Unsupported hosts/features are clearly identified.
- Do not claim universal synchronization.

### Phase 14 — Quality, performance, and release
**Work**
- Build golden JSON/MIDI/audio fixtures and regression/property tests.
- Inspect generated artifacts and add a human listening rubric.
- Benchmark CPU/RAM/disk use on the target Windows class.
- Review dependencies, licenses, notices, installers, logs, repair/uninstall, clean-machine behavior, and security.
- Produce a release candidate and installation guide.

**Exit gate**
- All automated workflows pass on the release commit.
- Clean Windows install and uninstall are verified.
- Musical review and DAW audition evidence are attached where relevant.
- Release notes separate implemented, automated-tested, device-tested, and musically-auditioned features.

### Phase 15 — MQAMIX Studio full workstation
**Work**
- Only after the engine gates are satisfied, implement the ten-screen design as a cohesive Windows-first workstation.
- Desktop shell, persistent project, transport, multitrack timeline, MIDI editor, mixer, sampler, maqam brush/curves, stem and transcription workspaces, generation, learning, and DAW connection.
- Integrate the engine through stable APIs; no duplicate musical logic in the UI.
- Build a full installer distinct from the Sound Lab-only installer.

**Exit gate**
- Every screen has working engine-backed behavior; no mock waveform, fake analysis, or placeholder buttons.
- Full project workflow, audio/MIDI, persistence, recovery, and DAW export pass.
- Installer is tested on a clean Windows environment.

## 5. Execution order and parallel work

The critical path is:
1. Phase 0 baseline revalidation.
2. Phase 1 event model.
3. Phases 2–5 source semantics, rhythm, maqam, harmony/bass.
4. Phases 6–9 melody, arrangement, instruments, style.
5. Phases 10–12 optional AI, project/API, integrated UI.
6. Phases 13–14 DAW and release validation.
7. Phase 15 MQAMIX Studio.

Independent work may proceed in parallel only when contracts are stable. External musical/source review must not block unrelated engineering, but blocked records must remain research-only.

## 6. Per-phase work protocol

For every work item:
1. Inspect existing implementation and tests before editing.
2. Write/update the relevant contract before changing behavior.
3. Implement one vertical slice with real input/output.
4. Add positive, negative, regression, and round-trip tests.
5. Run the smallest relevant test, then the full CI workflows.
6. Inspect generated MIDI/data artifacts, not just exit codes.
7. Update status and evidence in the completion ledger and roadmap.
8. Commit to the dedicated feature branch and open/update a draft PR.
9. Report exact commit, tests, limitations, and any external review still needed.

## 7. External dependencies and honest blockers

The following cannot be invented by implementation:
- Authoritative source notation key and clarifications.
- Qualified maqam/rhythm/harmony review for regional practice and musical validity.
- Traceable references and license/redistribution permissions.
- Human DAW audition on installed FL Studio and Cubase AI 16.
- Actual user instrument/sample inventory for reliable sound assignment.

If any is unavailable, continue independent implementation with clearly marked synthetic fixtures, keep the dependent production feature blocked, and document exactly what evidence is missing.

## 8. Definition of complete

The engine is complete only when all applicable phases have passed their exit gates. A successful build, attractive UI, parser, schema, or demo is not sufficient. The final deliverable must be installable, persistent, editable, offline-capable for its core, explainable, source-traceable, tested, and audibly validated in the target workflow.

**Current first action:** Phase 0 — revalidate the exact repository baseline and CI evidence, then begin Phase 1 and the highest-priority source-semantic work without promoting unreviewed records.
