"""Validated bridge from an EngineSession to the editable MIDI arrangement renderer."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from .arrangement import compile_arrangement_plan
from .engine import EngineSession, run_engine_stage


def validate_plan_against_session(session: EngineSession, plan: Mapping[str, Any]) -> None:
    if not isinstance(plan, Mapping):
        raise ValueError("render plan must be an object")
    brief = session.state.brief
    if plan.get("title") != brief.title:
        raise ValueError("render plan title does not match SongBrief")
    sections = plan.get("sections")
    if not isinstance(sections, list):
        raise ValueError("render plan sections must be an array")
    names = tuple(item.get("name") for item in sections if isinstance(item, Mapping))
    if names != brief.sections or len(names) != len(sections):
        raise ValueError("render plan section order does not match SongBrief")

    tempo = plan.get("tempo_bpm")
    if type(tempo) is not int:
        raise ValueError("render plan tempo_bpm must be an integer")
    if isinstance(brief.tempo_preference, (int, float)) and tempo != brief.tempo_preference:
        raise ValueError("render plan tempo conflicts with exact SongBrief BPM")
    if isinstance(brief.tempo_preference, tuple):
        if not brief.tempo_preference[0] <= tempo <= brief.tempo_preference[1]:
            raise ValueError("render plan tempo falls outside SongBrief BPM preference range")

    clock = session.state.master_clock
    if clock is not None:
        tempo_decision = clock.decisions.get("tempo_bpm")
        clock_tempo = tempo_decision.value if tempo_decision is not None else None
        if clock_tempo is not None and tempo != clock_tempo:
            raise ValueError("render plan tempo conflicts with resolved MasterClock")
        meter_decision = clock.decisions.get("meter")
        clock_meter = meter_decision.value if meter_decision is not None else None
        plan_meter = plan.get("meter")
        if clock_meter is not None:
            if not isinstance(plan_meter, Mapping) or (
                plan_meter.get("numerator"), plan_meter.get("denominator")
            ) != tuple(clock_meter):
                raise ValueError("render plan meter conflicts with resolved MasterClock")
        section_meters = {
            clock.meter_for(section) for section in brief.sections
            if clock.meter_for(section) is not None
        }
        if len(section_meters) > 1:
            raise ValueError(
                "current MIDI arrangement renderer supports one global meter; "
                "section-specific meter changes need renderer support first"
            )
        if section_meters:
            meter = next(iter(section_meters))
            if not isinstance(plan.get("meter"), Mapping) or (
                plan["meter"].get("numerator"), plan["meter"].get("denominator")
            ) != meter:
                raise ValueError("render plan meter does not match section meter decisions")

    if type(brief.tonic) is int and plan.get("root_midi") != brief.tonic:
        raise ValueError("render plan root_midi conflicts with SongBrief tonic")
    if brief.maqam is not None:
        maqam = plan.get("maqam")
        if not isinstance(maqam, Mapping) or maqam.get("maqam_id") != brief.maqam:
            raise ValueError("render plan maqam ID does not match SongBrief")
    if session.scale_definition is not None:
        maqam = plan.get("maqam")
        if not isinstance(maqam, Mapping) or maqam.get("maqam_id") != session.scale_definition.scale_id:
            raise ValueError("render plan scale does not match the bound source scale")


def render_session_to_midi(
    session: EngineSession,
    plan: Mapping[str, Any],
    output_path: str | Path,
    *,
    reroll_index: int = 0,
) -> tuple[EngineSession, dict[str, Any]]:
    """Render only production-eligible, session-consistent plans and record the result."""
    if not session.require_production:
        raise ValueError("research-mode sessions cannot render production MIDI")
    validate_plan_against_session(session, plan)
    destination = Path(output_path)

    def render(_state, _seed):
        result = compile_arrangement_plan(dict(plan), destination)
        return {
            "status": result["status"],
            "output": str(destination),
            "tempo_bpm": result["tempo_bpm"],
            "meter": result["meter"],
            "sections": result["sections"],
            "tracks": result["tracks"],
            "knowledge_status": result["knowledge_status"],
            "warnings": result["warnings"],
        }

    updated = run_engine_stage(
        session, "renderer", render, scope="song", reroll_index=reroll_index
    )
    return updated, dict(updated.state.stage_results[-1].payload)
