"""Versioned contracts and deterministic source-map/master-clock resolution.

This module is deliberately independent from musical generation. It turns explicit,
reviewable orchestration inputs into validated immutable decisions; it never infers
musical semantics from source-card prose.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math
from typing import Any, Mapping
from types import MappingProxyType


CONTRACT_VERSION = "1.0"
CLOCK_FIELDS = ("tempo_bpm", "meter", "tonic", "tuning", "swing")


def _freeze_value(value: Any) -> Any:
    """Recursively freeze JSON-like containers held by immutable contracts."""
    if isinstance(value, Mapping):
        return MappingProxyType({key: _freeze_value(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze_value(item) for item in value)
    if isinstance(value, (set, frozenset)):
        return frozenset(_freeze_value(item) for item in value)
    return value


def _thaw_value(value: Any) -> Any:
    """Convert frozen contract values back to JSON-compatible containers."""
    if isinstance(value, Mapping):
        return {key: _thaw_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_thaw_value(item) for item in value]
    if isinstance(value, (set, frozenset)):
        return sorted((_thaw_value(item) for item in value), key=repr)
    return value


@dataclass(frozen=True)
class Diagnostic:
    code: str
    message: str
    severity: str = "warning"
    path: str | None = None

    def __post_init__(self) -> None:
        if self.severity not in {"info", "warning", "error"}:
            raise ValueError("diagnostic severity must be info, warning, or error")


@dataclass(frozen=True)
class ConstraintSet:
    """Hard constraints are immutable requirements; soft preferences are advisory."""

    hard: Mapping[str, Any] = field(default_factory=dict)
    soft: Mapping[str, Any] = field(default_factory=dict)
    strictness: float = 0.5

    def __post_init__(self) -> None:
        if not isinstance(self.strictness, (int, float)) or isinstance(self.strictness, bool) or not math.isfinite(self.strictness) or not 0.0 <= self.strictness <= 1.0:
            raise ValueError("strictness must be a finite number between 0 and 1")
        if not isinstance(self.hard, Mapping) or not isinstance(self.soft, Mapping):
            raise ValueError("hard and soft constraints must be mappings")
        if set(self.hard) & set(self.soft):
            raise ValueError("a constraint key cannot be both hard and soft")
        object.__setattr__(self, "hard", _freeze_value(self.hard))
        object.__setattr__(self, "soft", _freeze_value(self.soft))


@dataclass(frozen=True)
class SongBrief:
    """Canonical intent contract; natural-language parsing is a separate stage."""

    title: str
    styles: tuple[str, ...]
    roles: tuple[str, ...]
    sections: tuple[str, ...]
    seed: int
    knowledge_version: str
    constraints: ConstraintSet = field(default_factory=ConstraintSet)
    schema_version: str = CONTRACT_VERSION
    style_weights: Mapping[str, float] = field(default_factory=dict)
    mood: tuple[str, ...] = ()
    tempo_preference: float | tuple[float, float] | None = None
    tonic: str | int | None = None
    maqam: str | None = None
    vocal: Mapping[str, Any] | None = None
    lyrics: str | Mapping[str, Any] | None = None
    references: tuple[str, ...] = ()
    arrangement_strictness: float = 0.5

    def __post_init__(self) -> None:
        if self.schema_version != CONTRACT_VERSION:
            raise ValueError(f"unsupported SongBrief schema_version: {self.schema_version}")
        if not isinstance(self.title, str) or not isinstance(self.knowledge_version, str):
            raise ValueError("SongBrief title and knowledge_version must be strings")
        if not isinstance(self.seed, int) or isinstance(self.seed, bool):
            raise ValueError("SongBrief seed must be an integer")
        if any(not isinstance(value, str) for value in (*self.styles, *self.roles, *self.sections)):
            raise ValueError("SongBrief styles, roles and sections must contain only strings")
        if not self.title.strip():
            raise ValueError("SongBrief title is required")
        if any(not style.strip() for style in self.styles):
            raise ValueError("SongBrief style IDs must be non-empty")
        if len(set(self.styles)) != len(self.styles):
            raise ValueError("SongBrief styles must be unique")
        if not self.roles or any(not role.strip() for role in self.roles):
            raise ValueError("SongBrief requires non-empty role names")
        if len(set(self.roles)) != len(self.roles):
            raise ValueError("SongBrief roles must be unique")
        if not self.sections or any(not section.strip() for section in self.sections):
            raise ValueError("SongBrief requires non-empty section names")
        if len(set(self.sections)) != len(self.sections):
            raise ValueError("SongBrief section names must be unique")
        if not self.knowledge_version.strip():
            raise ValueError("knowledge_version is required")
        if not isinstance(self.mood, (list, tuple)) or any(not isinstance(item, str) or not item.strip() for item in self.mood):
            raise ValueError("SongBrief mood entries must be non-empty strings")
        if not isinstance(self.references, (list, tuple)) or any(not isinstance(item, str) or not item.strip() for item in self.references):
            raise ValueError("SongBrief references must be non-empty strings")
        weights = dict(self.style_weights)
        if set(weights) - set(self.styles):
            raise ValueError("style_weights may only reference declared styles")
        for style_id, weight in weights.items():
            if isinstance(weight, bool) or not isinstance(weight, (int, float)) or not math.isfinite(weight) or weight < 0:
                raise ValueError(f"style weight for {style_id!r} must be finite and non-negative")
        if weights and math.fsum(weights.values()) <= 0:
            raise ValueError("style_weights must contain positive total weight")
        object.__setattr__(self, "style_weights", _freeze_value(weights))
        if self.tempo_preference is not None:
            value = self.tempo_preference
            if isinstance(value, (tuple, list)):
                if len(value) != 2 or any(
                    isinstance(item, bool) or not isinstance(item, (int, float))
                    or not math.isfinite(item) or not 20 <= item <= 400
                    for item in value
                ) or value[0] > value[1]:
                    raise ValueError("tempo_preference range must be ordered within 20..400 BPM")
                object.__setattr__(self, "tempo_preference", tuple(float(item) for item in value))
            elif isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not 20 <= value <= 400:
                raise ValueError("tempo_preference must be a BPM value or range within 20..400")
            else:
                object.__setattr__(self, "tempo_preference", float(value))
        if self.tonic is not None and not (
            (isinstance(self.tonic, str) and self.tonic.strip())
            or (type(self.tonic) is int and 0 <= self.tonic <= 127)
        ):
            raise ValueError("tonic must be a non-empty name or MIDI note integer")
        if self.maqam is not None and (not isinstance(self.maqam, str) or not self.maqam.strip()):
            raise ValueError("maqam must be a non-empty string when supplied")
        if self.vocal is not None and not isinstance(self.vocal, Mapping):
            raise ValueError("vocal brief must be an object")
        if self.lyrics is not None and not isinstance(self.lyrics, (str, Mapping)):
            raise ValueError("lyrics must be text or an object")
        if isinstance(self.arrangement_strictness, bool) or not isinstance(self.arrangement_strictness, (int, float)) or not math.isfinite(self.arrangement_strictness) or not 0 <= self.arrangement_strictness <= 1:
            raise ValueError("arrangement_strictness must be numeric in [0, 1]")
        object.__setattr__(self, "mood", tuple(self.mood))
        object.__setattr__(self, "references", tuple(self.references))
        if self.vocal is not None:
            object.__setattr__(self, "vocal", _freeze_value(self.vocal))
        if isinstance(self.lyrics, Mapping):
            object.__setattr__(self, "lyrics", _freeze_value(self.lyrics))


@dataclass(frozen=True)
class SourceChoice:
    """One source's contribution to a role/section cell.

    influence_strength expresses stylistic influence (0..1).
    mixture_weight expresses the relative share among selected sources.
    They are intentionally independent quantities.
    """

    style_id: str
    take: str = "default"
    influence_strength: float = 1.0
    mixture_weight: float = 1.0
    source_record_id: str | None = None
    review_status: str = "research_only"

    def __post_init__(self) -> None:
        if not self.style_id.strip():
            raise ValueError("source choice style_id is required")
        if not self.take.strip():
            raise ValueError("source choice take is required")
        if not isinstance(self.influence_strength, (int, float)) or isinstance(self.influence_strength, bool) or not math.isfinite(self.influence_strength) or not 0.0 <= self.influence_strength <= 1.0:
            raise ValueError("influence_strength must be a finite number between 0 and 1")
        if not isinstance(self.mixture_weight, (int, float)) or isinstance(self.mixture_weight, bool) or not math.isfinite(self.mixture_weight) or self.mixture_weight < 0.0:
            raise ValueError("mixture_weight must be a finite non-negative number")
        if self.review_status not in {"research_only", "reviewed", "approved", "blocked"}:
            raise ValueError("invalid source review_status")


@dataclass(frozen=True)
class SourceMap:
    """Defaults plus optional overrides keyed by (section, role).

    Overrides replace the whole cell, not merge with defaults. This avoids
    accidental double-counting and makes each decision explainable.
    """

    defaults: Mapping[str, tuple[SourceChoice, ...]]
    overrides: Mapping[tuple[str, str], tuple[SourceChoice, ...]] = field(default_factory=dict)
    schema_version: str = CONTRACT_VERSION

    def __post_init__(self) -> None:
        if self.schema_version != CONTRACT_VERSION:
            raise ValueError(f"unsupported SourceMap schema_version: {self.schema_version}")
        if not isinstance(self.defaults, Mapping) or not isinstance(self.overrides, Mapping):
            raise ValueError("SourceMap defaults and overrides must be mappings")
        if not self.defaults:
            raise ValueError("SourceMap requires at least one role default")
        for role, choices in self.defaults.items():
            _validate_cell(role, choices)
        for key, choices in self.overrides.items():
            if not isinstance(key, tuple) or len(key) != 2:
                raise ValueError("SourceMap override keys must be (section, role) tuples")
            section, role = key
            if not section or not role:
                raise ValueError("SourceMap override section and role must be non-empty")
            _validate_cell(f"{section}.{role}", choices)
        object.__setattr__(self, "defaults", _freeze_value(self.defaults))
        object.__setattr__(self, "overrides", _freeze_value(self.overrides))


@dataclass(frozen=True)
class ResolvedSource:
    style_id: str
    take: str
    influence_strength: float
    mixture_weight: float
    source_record_id: str | None
    review_status: str


@dataclass(frozen=True)
class ResolvedSourceCell:
    section: str
    role: str
    sources: tuple[ResolvedSource, ...]
    origin: str


def _validate_cell(path: str, choices: tuple[SourceChoice, ...]) -> None:
    if not isinstance(choices, tuple) or not choices:
        raise ValueError(f"source cell '{path}' must contain a non-empty tuple")
    if any(not isinstance(choice, SourceChoice) for choice in choices):
        raise ValueError(f"source cell '{path}' contains an invalid choice")
    if len({(choice.style_id, choice.take) for choice in choices}) != len(choices):
        raise ValueError(f"source cell '{path}' contains duplicate style/take choices")
    if sum(choice.mixture_weight for choice in choices) <= 0:
        raise ValueError(f"source cell '{path}' mixture weights must sum to more than zero")


def resolve_source_cell(source_map: SourceMap, section: str, role: str) -> ResolvedSourceCell:
    """Resolve one exact section × role cell and normalize only mixture weights."""
    key = (section, role)
    if key in source_map.overrides:
        choices, origin = source_map.overrides[key], "section_role_override"
    elif role in source_map.defaults:
        choices, origin = source_map.defaults[role], "role_default"
    else:
        raise ValueError(f"no source-map entry for role '{role}' or section '{section}'")

    total = sum(choice.mixture_weight for choice in choices)
    resolved = tuple(
        ResolvedSource(
            style_id=choice.style_id,
            take=choice.take,
            influence_strength=choice.influence_strength,
            mixture_weight=choice.mixture_weight / total,
            source_record_id=choice.source_record_id,
            review_status=choice.review_status,
        )
        for choice in choices
    )
    return ResolvedSourceCell(section, role, resolved, origin)


@dataclass(frozen=True)
class ClockProposal:
    """A named source proposing one or more master-clock fields."""

    source_id: str
    values: Mapping[str, Any]
    hard: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.source_id, str) or not self.source_id.strip():
            raise ValueError("clock proposal source_id is required")
        if not isinstance(self.hard, bool):
            raise ValueError("clock proposal hard must be a boolean")
        if not isinstance(self.values, Mapping) or not self.values:
            raise ValueError("clock proposal values must be a non-empty mapping")
        unknown = set(self.values) - set(CLOCK_FIELDS)
        if unknown:
            raise ValueError(f"unknown master-clock fields: {', '.join(sorted(unknown))}")
        object.__setattr__(self, "values", _freeze_value(self.values))


@dataclass(frozen=True)
class ClockFieldDecision:
    field: str
    value: Any
    owner: str
    contenders: tuple[str, ...]
    conflict: bool


def _validate_meter_value(value: Any) -> None:
    if (
        not isinstance(value, tuple) or len(value) != 2
        or any(not isinstance(part, int) or isinstance(part, bool) for part in value)
        or not 1 <= value[0] <= 32 or value[1] not in {1, 2, 4, 8, 16, 32}
    ):
        raise ValueError("meter must be a (numerator, denominator) integer tuple")


@dataclass(frozen=True)
class SectionMeterProposal:
    section: str
    source_id: str
    meter: tuple[int, int]
    hard: bool = False

    def __post_init__(self) -> None:
        if not self.section.strip() or not self.source_id.strip():
            raise ValueError("section meter proposal requires section and source_id")
        if type(self.hard) is not bool:
            raise ValueError("section meter proposal hard must be a boolean")
        _validate_meter_value(self.meter)


@dataclass(frozen=True)
class SectionMeterDecision:
    section: str
    meter: tuple[int, int]
    owner: str
    locked: bool
    contenders: tuple[str, ...]


@dataclass(frozen=True)
class SectionMeterResolution:
    decisions: Mapping[str, SectionMeterDecision]
    diagnostics: tuple[Diagnostic, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "decisions", _freeze_value(self.decisions))


def resolve_section_meters(
    sections: tuple[str, ...],
    proposals: tuple[SectionMeterProposal, ...],
    precedence: tuple[str, ...],
    *,
    user_locks: Mapping[str, tuple[int, int]] | None = None,
) -> SectionMeterResolution:
    """Resolve one meter per section; explicit user locks override source proposals."""
    if not sections or any(not isinstance(item, str) or not item.strip() for item in sections):
        raise ValueError("sections must contain non-empty names")
    if len(set(sections)) != len(sections):
        raise ValueError("section names must be unique")
    if any(not isinstance(item, str) or not item.strip() for item in precedence):
        raise ValueError("meter source precedence must contain non-empty source IDs")
    if len(set(precedence)) != len(precedence):
        raise ValueError("meter source precedence must not contain duplicates")
    unknown_sections = {item.section for item in proposals} - set(sections)
    if unknown_sections:
        raise ValueError(f"meter proposals reference unknown sections: {sorted(unknown_sections)}")
    locks = dict(user_locks or {})
    unknown_locks = set(locks) - set(sections)
    if unknown_locks:
        raise ValueError(f"meter locks reference unknown sections: {sorted(unknown_locks)}")
    for meter in locks.values():
        _validate_meter_value(meter)

    decisions: dict[str, SectionMeterDecision] = {}
    diagnostics: list[Diagnostic] = []
    for section in sections:
        candidates = tuple(item for item in proposals if item.section == section)
        distinct_hard = {item.meter for item in candidates if item.hard}
        if section in locks:
            chosen = locks[section]
            owner = "user_lock"
            locked = True
            if distinct_hard and distinct_hard != {chosen}:
                diagnostics.append(Diagnostic(
                    "SECTION_METER_LOCK_OVERRIDE",
                    f"User-locked meter {chosen} overrides conflicting hard proposals {sorted(distinct_hard)}.",
                    "warning", section,
                ))
        else:
            if len(distinct_hard) > 1:
                raise ValueError(
                    f"conflicting hard meter proposals for section {section!r}: {sorted(distinct_hard)}"
                )
            if distinct_hard:
                chosen = next(iter(distinct_hard))
                owner = next(item.source_id for item in candidates if item.hard and item.meter == chosen)
            else:
                owner = next(
                    (source_id for source_id in precedence
                     if any(item.source_id == source_id for item in candidates)),
                    "",
                )
                if not owner:
                    raise ValueError(f"no meter proposal matches precedence for section {section!r}")
                owned_values = {item.meter for item in candidates if item.source_id == owner}
                if len(owned_values) != 1:
                    raise ValueError(f"source {owner!r} proposes conflicting meters for section {section!r}")
                chosen = next(iter(owned_values))
            locked = False

        contenders = tuple(dict.fromkeys(item.source_id for item in candidates))
        for item in candidates:
            if item.meter != chosen:
                diagnostics.append(Diagnostic(
                    "SECTION_METER_CONFLICT",
                    f"Selected {chosen}; {item.source_id} proposed {item.meter}.",
                    "warning", section,
                ))
        decisions[section] = SectionMeterDecision(
            section, chosen, owner, locked, contenders
        )
    return SectionMeterResolution(decisions, tuple(diagnostics))


@dataclass(frozen=True)
class MasterClock:
    decisions: Mapping[str, ClockFieldDecision]
    diagnostics: tuple[Diagnostic, ...] = ()
    section_meters: Mapping[str, SectionMeterDecision] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "decisions", _freeze_value(self.decisions))
        object.__setattr__(self, "section_meters", _freeze_value(self.section_meters))

    def value(self, field_name: str) -> Any:
        try:
            return self.decisions[field_name].value
        except KeyError as exc:
            raise KeyError(f"master-clock field '{field_name}' has no resolved value") from exc

    def meter_for(self, section: str) -> tuple[int, int]:
        if section in self.section_meters:
            return self.section_meters[section].meter
        return self.value("meter")


def attach_section_meters(
    clock: MasterClock,
    resolution: SectionMeterResolution,
) -> MasterClock:
    """Return a clock snapshot carrying per-section meter decisions and diagnostics."""
    return MasterClock(
        decisions=clock.decisions,
        diagnostics=(*clock.diagnostics, *resolution.diagnostics),
        section_meters=resolution.decisions,
    )


def user_clock_locks_from_brief(brief: SongBrief) -> dict[str, Any]:
    """Extract exact user clock values; a BPM range remains a preference, not a lock."""
    locks: dict[str, Any] = {}
    if isinstance(brief.tempo_preference, (int, float)):
        locks["tempo_bpm"] = float(brief.tempo_preference)
    if brief.tonic is not None:
        locks["tonic"] = brief.tonic
    return locks


def resolve_master_clock(
    proposals: tuple[ClockProposal, ...],
    precedence: Mapping[str, tuple[str, ...]],
    *,
    locked: Mapping[str, Any] | None = None,
) -> MasterClock:
    """Resolve each clock field with its own explicit source precedence.

    A lock wins for its field. Otherwise the first proposing source in that
    field's precedence list wins. Conflicts are reported, never silently hidden.
    """
    locked = locked or {}
    unknown_locks = set(locked) - set(CLOCK_FIELDS)
    if unknown_locks:
        raise ValueError(f"unknown locked clock fields: {', '.join(sorted(unknown_locks))}")
    proposal_ids = [proposal.source_id for proposal in proposals]
    if len(set(proposal_ids)) != len(proposal_ids):
        raise ValueError("clock proposal source_id values must be unique")

    decisions: dict[str, ClockFieldDecision] = {}
    diagnostics: list[Diagnostic] = []
    by_id = {proposal.source_id: proposal for proposal in proposals}

    for field_name in CLOCK_FIELDS:
        contenders = tuple(p.source_id for p in proposals if field_name in p.values)
        if field_name in locked:
            decisions[field_name] = ClockFieldDecision(
                field_name, locked[field_name], "user_lock", contenders, bool(contenders)
            )
            if contenders:
                diagnostics.append(Diagnostic(
                    "CLOCK_LOCK_OVERRIDES_PROPOSALS",
                    f"User-locked {field_name} overrides proposals from: {', '.join(contenders)}.",
                    "info", field_name,
                ))
            continue

        hard_contenders = tuple(
            source_id for source_id in contenders if by_id[source_id].hard
        )
        if hard_contenders:
            hard_values = [by_id[source_id].values[field_name] for source_id in hard_contenders]
            if any(value != hard_values[0] for value in hard_values[1:]):
                raise ValueError(
                    f"conflicting hard proposals for '{field_name}' from: {', '.join(hard_contenders)}"
                )
            winner = hard_contenders[0]
        else:
            order = precedence.get(field_name)
            if not order:
                if contenders:
                    raise ValueError(f"precedence is required for proposed clock field '{field_name}'")
                continue
            unknown_sources = set(order) - set(by_id)
            if unknown_sources:
                raise ValueError(
                    f"precedence for '{field_name}' references unknown sources: {', '.join(sorted(unknown_sources))}"
                )
            winner = next((source_id for source_id in order if source_id in contenders), None)
            if winner is None:
                continue
        proposed_values = [by_id[source_id].values[field_name] for source_id in contenders]
        conflict = any(value != proposed_values[0] for value in proposed_values[1:])
        decisions[field_name] = ClockFieldDecision(
            field_name, by_id[winner].values[field_name], winner, contenders, conflict
        )
        if conflict:
            diagnostics.append(Diagnostic(
                "CLOCK_FIELD_CONFLICT",
                f"Conflicting {field_name} proposals from {', '.join(contenders)}; "
                f"'{winner}' wins by explicit field precedence.",
                "warning", field_name,
            ))

    return MasterClock(decisions, tuple(diagnostics))


@dataclass(frozen=True)
class StageResult:
    stage: str
    input_state_id: str
    output_state_id: str
    payload: Mapping[str, Any]
    diagnostics: tuple[Diagnostic, ...] = ()
    seed: int = 0
    scope: str = "song"

    def __post_init__(self) -> None:
        if not self.stage.strip() or not self.input_state_id.strip() or not self.output_state_id.strip():
            raise ValueError("StageResult requires stage and state identifiers")
        if not isinstance(self.seed, int) or isinstance(self.seed, bool):
            raise ValueError("StageResult seed must be an integer")
        if not isinstance(self.scope, str) or not self.scope.strip():
            raise ValueError("StageResult scope is required")
        if not isinstance(self.payload, Mapping):
            raise ValueError("StageResult payload must be a mapping")
        if not isinstance(self.diagnostics, (list, tuple)) or any(not isinstance(item, Diagnostic) for item in self.diagnostics):
            raise ValueError("StageResult diagnostics must contain Diagnostic values")
        object.__setattr__(self, "payload", _freeze_value(self.payload))
        object.__setattr__(self, "diagnostics", tuple(self.diagnostics))


@dataclass(frozen=True)
class SongState:
    """Frozen orchestration snapshot shell; nested mappings are treated as read-only by contract."""

    state_id: str
    brief: SongBrief
    source_map: SourceMap
    master_clock: MasterClock | None = None
    stage_results: tuple[StageResult, ...] = ()
    locked_scopes: frozenset[str] = frozenset()
    parent_state_id: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.state_id, str) or not self.state_id.strip():
            raise ValueError("SongState state_id is required")
        if not isinstance(self.brief, SongBrief) or not isinstance(self.source_map, SourceMap):
            raise ValueError("SongState requires a SongBrief and SourceMap")
        if self.master_clock is not None and not isinstance(self.master_clock, MasterClock):
            raise ValueError("SongState master_clock must be a MasterClock")
        if not isinstance(self.stage_results, (list, tuple)) or any(not isinstance(item, StageResult) for item in self.stage_results):
            raise ValueError("SongState stage_results must contain StageResult values")
        if any(not isinstance(scope, str) or not scope.strip() for scope in self.locked_scopes):
            raise ValueError("locked scopes must be non-empty strings")
        if self.parent_state_id is not None and (not isinstance(self.parent_state_id, str) or not self.parent_state_id.strip()):
            raise ValueError("parent_state_id must be a non-empty string when supplied")
        object.__setattr__(self, "stage_results", tuple(self.stage_results))
        object.__setattr__(self, "locked_scopes", frozenset(self.locked_scopes))



def validate_source_map_for_brief(source_map: SourceMap, brief: SongBrief) -> tuple[ResolvedSourceCell, ...]:
    """Resolve every requested role in every section; fail on any missing cell."""
    cells = []
    for section in brief.sections:
        for role in brief.roles:
            cells.append(resolve_source_cell(source_map, section, role))
    return tuple(cells)


def validate_master_clock_values(clock: MasterClock) -> None:
    """Apply basic transport-level checks without guessing musical interpretations."""
    tempo = clock.decisions.get("tempo_bpm")
    if tempo is not None:
        value = tempo.value
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not 20 <= value <= 400:
            raise ValueError("master-clock tempo_bpm must be numeric and between 20 and 400")
    meter = clock.decisions.get("meter")
    if meter is not None:
        value = meter.value
        try:
            _validate_meter_value(value)
        except ValueError as exc:
            raise ValueError("master-clock meter must be a (numerator, denominator) integer tuple") from exc
    swing = clock.decisions.get("swing")
    if swing is not None:
        value = swing.value
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0.0 <= value <= 1.0:
            raise ValueError("master-clock swing must be numeric and between 0 and 1")


def song_brief_to_dict(brief: SongBrief) -> dict[str, Any]:
    """Return the canonical JSON-compatible SongBrief representation."""
    return {
        "schema_version": brief.schema_version,
        "title": brief.title,
        "styles": list(brief.styles),
        "roles": list(brief.roles),
        "sections": list(brief.sections),
        "seed": brief.seed,
        "knowledge_version": brief.knowledge_version,
        "style_weights": _thaw_value(brief.style_weights),
        "mood": list(brief.mood),
        "tempo_preference": _thaw_value(brief.tempo_preference),
        "tonic": brief.tonic,
        "maqam": brief.maqam,
        "vocal": _thaw_value(brief.vocal),
        "lyrics": _thaw_value(brief.lyrics),
        "references": list(brief.references),
        "arrangement_strictness": brief.arrangement_strictness,
        "constraints": {
            "hard": _thaw_value(brief.constraints.hard),
            "soft": _thaw_value(brief.constraints.soft),
            "strictness": brief.constraints.strictness,
        },
    }


def song_brief_from_dict(data: Mapping[str, Any]) -> SongBrief:
    """Parse a canonical SongBrief object without accepting unknown top-level keys."""
    if not isinstance(data, Mapping):
        raise ValueError("SongBrief payload must be an object")
    allowed = {
        "schema_version", "title", "styles", "roles", "sections",
        "seed", "knowledge_version", "constraints", "style_weights", "mood",
        "tempo_preference", "tonic", "maqam", "vocal", "lyrics", "references",
        "arrangement_strictness",
    }
    unknown = set(data) - allowed
    if unknown:
        raise ValueError(f"unknown SongBrief fields: {', '.join(sorted(unknown))}")
    if not isinstance(data.get("style_weights", {}), Mapping):
        raise ValueError("SongBrief style_weights must be an object")
    for field_name in ("mood", "references"):
        if not isinstance(data.get(field_name, ()), (list, tuple)):
            raise ValueError(f"SongBrief {field_name} must be an array")
    if data.get("vocal") is not None and not isinstance(data.get("vocal"), Mapping):
        raise ValueError("SongBrief vocal must be an object")
    if data.get("lyrics") is not None and not isinstance(data.get("lyrics"), (str, Mapping)):
        raise ValueError("SongBrief lyrics must be text or an object")
    constraints_data = data.get("constraints", {})
    if not isinstance(constraints_data, Mapping):
        raise ValueError("SongBrief constraints must be an object")
    unknown_constraints = set(constraints_data) - {"hard", "soft", "strictness"}
    if unknown_constraints:
        raise ValueError(f"unknown constraint fields: {', '.join(sorted(unknown_constraints))}")
    for field_name in ("hard", "soft"):
        if not isinstance(constraints_data.get(field_name, {}), Mapping):
            raise ValueError(f"constraints.{field_name} must be an object")
    for field_name in ("styles", "roles", "sections"):
        if not isinstance(data.get(field_name, []), (list, tuple)):
            raise ValueError(f"SongBrief {field_name} must be an array")
    seed_value = data.get("seed", 0)
    if not isinstance(seed_value, int) or isinstance(seed_value, bool):
        raise ValueError("SongBrief seed must be an integer (booleans and floats are not accepted)")
    seed = seed_value
    for field_name in ("styles", "roles", "sections"):
        if any(not isinstance(value, str) for value in data.get(field_name, [])):
            raise ValueError(f"SongBrief {field_name} entries must be strings")
    return SongBrief(
        title=str(data.get("title", "")),
        styles=tuple(str(value) for value in data.get("styles", ())),
        roles=tuple(str(value) for value in data.get("roles", ())),
        sections=tuple(str(value) for value in data.get("sections", ())),
        seed=seed,
        knowledge_version=str(data.get("knowledge_version", "")),
        constraints=ConstraintSet(
            hard=dict(constraints_data.get("hard", {})),
            soft=dict(constraints_data.get("soft", {})),
            strictness=constraints_data.get("strictness", 0.5),
        ),
        schema_version=str(data.get("schema_version", CONTRACT_VERSION)),
        style_weights=dict(data.get("style_weights", {})),
        mood=tuple(data.get("mood", ())),
        tempo_preference=(
            tuple(data["tempo_preference"])
            if isinstance(data.get("tempo_preference"), (list, tuple))
            else data.get("tempo_preference")
        ),
        tonic=data.get("tonic"),
        maqam=data.get("maqam"),
        vocal=data.get("vocal"),
        lyrics=data.get("lyrics"),
        references=tuple(data.get("references", ())),
        arrangement_strictness=data.get("arrangement_strictness", 0.5),
    )


@dataclass(frozen=True)
class SourceMapKnowledgeBinding:
    section: str
    role: str
    style_id: str
    knowledge_id: str
    review_status: str
    production_eligible: bool
    mixture_weight: float
    influence_strength: float
    take: str = "default"


@dataclass(frozen=True)
class SourceMapKnowledgeResolution:
    bindings: tuple[SourceMapKnowledgeBinding, ...]
    diagnostics: tuple[Diagnostic, ...]


def resolve_source_map_knowledge(
    source_map: SourceMap,
    brief: SongBrief,
    knowledge_index: Any,
    *,
    require_production: bool = True,
) -> SourceMapKnowledgeResolution:
    """Bind every selected style to an exact genre record without trusting caller status.

    In production mode, research-only, blocked, ambiguous and missing records fail
    closed. Research mode returns traceable bindings and warning diagnostics.
    """
    bindings: list[SourceMapKnowledgeBinding] = []
    diagnostics: list[Diagnostic] = []
    for cell in validate_source_map_for_brief(source_map, brief):
        for choice in cell.sources:
            if choice.review_status == "blocked":
                raise ValueError(
                    f"blocked source choice {choice.style_id!r} in {cell.section}.{cell.role}"
                )
            resolution = knowledge_index.lookup(
                "genre", choice.style_id, include_research=not require_production
            )
            record = resolution.record
            if record is None:
                raise ValueError(
                    f"cannot bind genre {choice.style_id!r} in {cell.section}.{cell.role}: "
                    f"{resolution.status}; {'; '.join(resolution.warnings)}"
                )
            if choice.source_record_id and choice.source_record_id != record.knowledge_id:
                raise ValueError(
                    f"source_record_id mismatch for {choice.style_id!r}: "
                    f"expected {record.knowledge_id!r}, got {choice.source_record_id!r}"
                )
            if require_production and not record.production_eligible:
                raise ValueError(f"genre {choice.style_id!r} is not production eligible")
            bindings.append(SourceMapKnowledgeBinding(
                section=cell.section,
                role=cell.role,
                style_id=choice.style_id,
                knowledge_id=record.knowledge_id,
                review_status=record.review_status,
                production_eligible=record.production_eligible,
                mixture_weight=choice.mixture_weight,
                influence_strength=choice.influence_strength,
                take=choice.take,
            ))
            if not record.production_eligible:
                diagnostics.append(Diagnostic(
                    "SOURCE_RESEARCH_ONLY",
                    f"{record.knowledge_id} is bound for research inspection only.",
                    "warning", f"{cell.section}.{cell.role}",
                ))
    return SourceMapKnowledgeResolution(tuple(bindings), tuple(diagnostics))


def source_map_to_dict(source_map: SourceMap) -> dict[str, Any]:
    """Return a stable JSON-compatible representation of defaults and overrides."""
    def choice_dict(choice: SourceChoice) -> dict[str, Any]:
        return {
            "style_id": choice.style_id,
            "take": choice.take,
            "influence_strength": choice.influence_strength,
            "mixture_weight": choice.mixture_weight,
            "source_record_id": choice.source_record_id,
            "review_status": choice.review_status,
        }

    return {
        "schema_version": source_map.schema_version,
        "defaults": {
            role: [choice_dict(choice) for choice in choices]
            for role, choices in sorted(source_map.defaults.items())
        },
        "overrides": [
            {
                "section": section,
                "role": role,
                "sources": [choice_dict(choice) for choice in choices],
            }
            for (section, role), choices in sorted(source_map.overrides.items())
        ],
    }


def source_map_from_dict(data: Mapping[str, Any]) -> SourceMap:
    """Parse canonical SourceMap JSON; tuple-key overrides are represented as records."""
    if not isinstance(data, Mapping):
        raise ValueError("SourceMap payload must be an object")
    if set(data) - {"schema_version", "defaults", "overrides"}:
        raise ValueError("SourceMap contains unknown top-level fields")
    defaults_data = data.get("defaults")
    overrides_data = data.get("overrides", [])
    if not isinstance(defaults_data, Mapping) or not isinstance(overrides_data, list):
        raise ValueError("SourceMap defaults must be an object and overrides an array")

    def parse_choices(values: Any, path: str) -> tuple[SourceChoice, ...]:
        if not isinstance(values, list):
            raise ValueError(f"{path} must be an array")
        choices = []
        for index, item in enumerate(values):
            if not isinstance(item, Mapping):
                raise ValueError(f"{path}[{index}] must be an object")
            allowed = {
                "style_id", "take", "influence_strength", "mixture_weight",
                "source_record_id", "review_status",
            }
            if set(item) - allowed:
                raise ValueError(f"{path}[{index}] contains unknown fields")
            choices.append(SourceChoice(**dict(item)))
        return tuple(choices)

    defaults = {
        str(role): parse_choices(values, f"defaults.{role}")
        for role, values in defaults_data.items()
    }
    overrides: dict[tuple[str, str], tuple[SourceChoice, ...]] = {}
    for index, item in enumerate(overrides_data):
        if not isinstance(item, Mapping) or set(item) != {"section", "role", "sources"}:
            raise ValueError(f"overrides[{index}] must contain section, role and sources only")
        key = (str(item["section"]), str(item["role"]))
        if key in overrides:
            raise ValueError(f"duplicate SourceMap override: {key}")
        overrides[key] = parse_choices(item["sources"], f"overrides[{index}].sources")
    return SourceMap(
        defaults=defaults,
        overrides=overrides,
        schema_version=str(data.get("schema_version", CONTRACT_VERSION)),
    )



def build_source_map_from_brief_styles(
    brief: SongBrief,
    *,
    take_by_role: Mapping[str, str] | None = None,
    influence_strength_by_style: Mapping[str, float] | None = None,
    review_status: str = "research_only",
) -> SourceMap:
    """Build a uniform role default map from explicit brief style weights.

    This helper is opt-in. Per-role and per-section overrides remain available,
    and unreviewed source IDs are never promoted by this constructor.
    """
    if not brief.styles:
        raise ValueError("SongBrief must declare at least one style to build a source map")
    takes = dict(take_by_role or {})
    strengths = dict(influence_strength_by_style or {})
    if set(takes) - set(brief.roles):
        raise ValueError("take_by_role references roles absent from SongBrief")
    if set(strengths) - set(brief.styles):
        raise ValueError("influence_strength_by_style references styles absent from SongBrief")
    weights = dict(brief.style_weights) or {style_id: 1.0 for style_id in brief.styles}
    defaults: dict[str, tuple[SourceChoice, ...]] = {}
    for role in brief.roles:
        defaults[role] = tuple(
            SourceChoice(
                style_id=style_id,
                take=takes.get(role, "default"),
                influence_strength=strengths.get(style_id, 1.0),
                mixture_weight=weights.get(style_id, 0.0),
                review_status=review_status,
            )
            for style_id in brief.styles
        )
    return SourceMap(defaults=defaults)



def resolve_brief_master_clock(
    brief: SongBrief,
    proposals: Sequence[ClockProposal],
    precedence: Mapping[str, tuple[str, ...]],
    *,
    section_meter_proposals: Sequence[SectionMeterProposal] = (),
    section_precedence: Sequence[str] = (),
    user_section_meter_locks: Mapping[str, tuple[int, int]] | None = None,
    extra_user_locks: Mapping[str, Any] | None = None,
) -> MasterClock:
    """Resolve one shared clock while preserving exact user BPM/tonic locks."""
    user_locks = user_clock_locks_from_brief(brief)
    if extra_user_locks:
        user_locks.update(extra_user_locks)
    clock = resolve_master_clock(proposals, precedence, locked=user_locks)
    if section_meter_proposals or user_section_meter_locks:
        section_meters = resolve_section_meters(
            brief.sections,
            section_meter_proposals,
            section_precedence,
            user_locks=user_section_meter_locks,
        )
        clock = attach_section_meters(clock, section_meters)
    return clock
