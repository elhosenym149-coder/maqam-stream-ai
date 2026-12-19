"""Source-driven instrument-role arrangement with explicit optional probabilities."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import math
from typing import TYPE_CHECKING, Mapping

if TYPE_CHECKING:
    from .engine import BoundRoleProfile
from .orchestration import Diagnostic
from .probability import ConditionalRule, WeightedCandidate, resolve_weighted_choice


@dataclass(frozen=True)
class InstrumentOption:
    instrument_id: str
    role: str
    importance: str
    techniques: tuple[str, ...]
    source_style_id: str
    source_record_id: str
    mixture_weight: float
    influence_strength: float
    sections: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.instrument_id.strip() or not self.role.strip():
            raise ValueError("instrument option requires instrument_id and role")
        if self.importance not in {"core", "common", "optional"}:
            raise ValueError(f"unknown instrument importance {self.importance!r}")
        if any(not isinstance(item, str) or not item.strip() for item in self.techniques):
            raise ValueError("instrument techniques must be non-empty strings")
        if not math.isfinite(self.mixture_weight) or self.mixture_weight < 0:
            raise ValueError("mixture_weight must be finite and non-negative")
        if not math.isfinite(self.influence_strength) or not 0 <= self.influence_strength <= 1:
            raise ValueError("influence_strength must be in [0, 1]")


@dataclass(frozen=True)
class InstrumentAssignment:
    section: str
    role: str
    instrument_id: str
    source_style_id: str
    source_record_id: str
    importance: str
    selected: bool
    inclusion_probability: float | None
    reason: str
    techniques: tuple[str, ...]
    mixture_weight: float
    influence_strength: float


@dataclass(frozen=True)
class ArrangementPlan:
    assignments: tuple[InstrumentAssignment, ...]
    diagnostics: tuple[Diagnostic, ...]

    def selected(self, section: str, role: str) -> tuple[InstrumentAssignment, ...]:
        return tuple(
            item for item in self.assignments
            if item.section == section and item.role == role and item.selected
        )


def _options(bound: BoundRoleProfile) -> tuple[InstrumentOption, ...]:
    raw = bound.profile.fields.get("instrument_roles", ())
    options: list[InstrumentOption] = []
    for item in raw:
        if not isinstance(item, Mapping):
            raise ValueError("instrument role entry must be an object")
        instrument_id = item.get("id")
        role = item.get("role")
        importance = item.get("importance")
        if not all(isinstance(value, str) and value.strip() for value in (instrument_id, role, importance)):
            raise ValueError("instrument role requires explicit id, role and importance")
        if role != bound.role and not (bound.role == "drums" and role == "percussion"):
            continue
        techniques = item.get("techniques", ())
        if not isinstance(techniques, (list, tuple)):
            raise ValueError(f"instrument {instrument_id!r} techniques must be a list")
        sections = item.get("sections", ())
        if not isinstance(sections, (list, tuple)):
            raise ValueError(f"instrument {instrument_id!r} sections must be a list")
        options.append(InstrumentOption(
            instrument_id=instrument_id,
            role=bound.role,
            importance=importance,
            techniques=tuple(techniques),
            source_style_id=bound.style_id,
            source_record_id=bound.profile.source_record_id,
            mixture_weight=bound.mixture_weight,
            influence_strength=bound.influence_strength,
            sections=tuple(sections),
        ))
    return tuple(options)


def _choice_seed(seed: int, option: InstrumentOption, section: str) -> int:
    material = f"{seed}:{section}:{option.role}:{option.source_record_id}:{option.instrument_id}".encode()
    return int.from_bytes(hashlib.sha256(material).digest()[:8], "big")


def arrange_from_role_profiles(
    role_profiles: tuple[BoundRoleProfile, ...] | list[BoundRoleProfile],
    *,
    energy_by_section: Mapping[str, float],
    seed: int,
    probability_overrides: Mapping[str, float] | None = None,
    user_overrides: Mapping[tuple[str, str, str], bool] | None = None,
    conditionals: tuple[ConditionalRule, ...] = (),
) -> ArrangementPlan:
    """Choose instruments per section/role without inventing common/optional rates.

    Core instruments are included unless explicitly muted. Common/optional
    instruments require an explicit probability override or user on/off choice.
    """
    if type(seed) is not int:
        raise ValueError("arrangement seed must be an integer")
    probabilities = dict(probability_overrides or {})
    overrides = dict(user_overrides or {})
    for instrument_id, probability in probabilities.items():
        if isinstance(probability, bool) or not isinstance(probability, (int, float)) or not math.isfinite(probability) or not 0 <= probability <= 1:
            raise ValueError(f"probability override for {instrument_id!r} must be in [0, 1]")
    if any(type(value) is not bool for value in overrides.values()):
        raise ValueError("user instrument overrides must be booleans")

    assignments: list[InstrumentAssignment] = []
    diagnostics: list[Diagnostic] = []
    prepared = [(bound, _options(bound)) for bound in role_profiles]
    known_ids = {option.instrument_id for _, options in prepared for option in options}
    unknown_probability_ids = set(probabilities) - known_ids
    if unknown_probability_ids:
        raise ValueError(f"probability overrides reference unknown instruments: {sorted(unknown_probability_ids)}")
    known_override_keys = {
        (bound.section, bound.role, option.instrument_id)
        for bound, options in prepared for option in options
    }
    unknown_override_keys = set(overrides) - known_override_keys
    if unknown_override_keys:
        raise ValueError(f"user overrides reference unknown section/role/instrument cells: {sorted(unknown_override_keys)}")
    for bound, options in prepared:
        if bound.section not in energy_by_section:
            raise ValueError(f"missing explicit section energy for {bound.section!r}")
        energy = energy_by_section[bound.section]
        if isinstance(energy, bool) or not isinstance(energy, (int, float)) or not math.isfinite(energy) or not 0 <= energy <= 1:
            raise ValueError(f"section energy for {bound.section!r} must be in [0, 1]")
        if not options:
            diagnostics.append(Diagnostic(
                "ARRANGER_NO_ROLE_INSTRUMENTS",
                f"No source instrument entries were mapped to role {bound.role!r}.",
                "warning", f"{bound.section}.{bound.role}",
            ))
        for option in options:
            if option.mixture_weight == 0:
                continue
            if option.sections and bound.section not in option.sections:
                continue
            override_key = (bound.section, bound.role, option.instrument_id)
            if override_key in overrides:
                selected = overrides[override_key]
                probability = 1.0 if selected else 0.0
                reason = "user_override"
            elif option.importance == "core":
                selected = True
                probability = 1.0
                reason = "core"
            elif option.instrument_id not in probabilities:
                selected = False
                probability = None
                reason = "missing_probability"
                diagnostics.append(Diagnostic(
                    "ARRANGER_MISSING_OPTIONAL_PROBABILITY",
                    f"{option.importance} instrument {option.instrument_id!r} has no explicit inclusion probability; left unselected.",
                    "warning", f"{bound.section}.{bound.role}",
                ))
            else:
                probability = float(probabilities[option.instrument_id])
                context = {
                    "section": bound.section,
                    "role": bound.role,
                    "energy": float(energy),
                    "importance": option.importance,
                }
                result = resolve_weighted_choice(
                    (
                        WeightedCandidate("include", probability),
                        WeightedCandidate("exclude", 1.0 - probability),
                    ),
                    seed=_choice_seed(seed, option, bound.section),
                    context=context,
                    rules=conditionals,
                )
                selected = result.chosen_id == "include"
                trace = {item.candidate_id: item.probability for item in result.trace}
                probability = trace["include"]
                reason = "conditional_weighted_choice"
            assignments.append(InstrumentAssignment(
                section=bound.section,
                role=bound.role,
                instrument_id=option.instrument_id,
                source_style_id=option.source_style_id,
                source_record_id=option.source_record_id,
                importance=option.importance,
                selected=selected,
                inclusion_probability=probability,
                reason=reason,
                techniques=option.techniques,
                mixture_weight=option.mixture_weight,
                influence_strength=option.influence_strength,
            ))
    grouped: dict[tuple[str, str, str], list[InstrumentAssignment]] = {}
    for item in assignments:
        grouped.setdefault((item.section, item.role, item.instrument_id), []).append(item)
    for (section, role, instrument_id), contributions in grouped.items():
        if len(contributions) > 1:
            diagnostics.append(Diagnostic(
                "ARRANGER_DUPLICATE_SOURCE_CONTRIBUTIONS",
                f"Instrument {instrument_id!r} appears in {len(contributions)} source profiles; contributions are kept separate until identity-core merge rules are reviewed.",
                "warning", f"{section}.{role}",
            ))
    return ArrangementPlan(tuple(assignments), tuple(diagnostics))
