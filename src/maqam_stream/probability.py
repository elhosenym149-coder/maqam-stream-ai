"""Deterministic weighted choice with explicit hard eligibility and soft conditionals.

This is the generic probability layer described by engine-architecture v0.2.
It does not invent music-specific probabilities; callers supply candidates,
weights, context and conditional rules from reviewed knowledge or user choices.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import random
from types import MappingProxyType
from typing import Any, Mapping


def _freeze(value: Any) -> Any:
    if isinstance(value, Mapping):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(item) for item in value)
    if isinstance(value, (set, frozenset)):
        return frozenset(_freeze(item) for item in value)
    return value


@dataclass(frozen=True)
class WeightedCandidate:
    candidate_id: str
    weight: float
    eligible: bool = True
    attributes: Mapping[str, Any] | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.candidate_id, str) or not self.candidate_id.strip():
            raise ValueError("candidate_id is required")
        if isinstance(self.weight, bool) or not isinstance(self.weight, (int, float)):
            raise ValueError("candidate weight must be numeric")
        if not math.isfinite(float(self.weight)) or self.weight < 0:
            raise ValueError("candidate weight must be finite and non-negative")
        if type(self.eligible) is not bool:
            raise ValueError("candidate eligible must be a boolean")
        if self.attributes is not None and not isinstance(self.attributes, Mapping):
            raise ValueError("candidate attributes must be a mapping")
        object.__setattr__(self, "attributes", _freeze(self.attributes or {}))


@dataclass(frozen=True)
class ConditionalRule:
    rule_id: str
    context_key: str
    context_equals: Any
    multiplier: float
    candidate_ids: tuple[str, ...] = ()
    priority: int = 0

    def __post_init__(self) -> None:
        if not self.rule_id.strip() or not self.context_key.strip():
            raise ValueError("conditional rule requires rule_id and context_key")
        if isinstance(self.multiplier, bool) or not isinstance(self.multiplier, (int, float)):
            raise ValueError("conditional multiplier must be numeric")
        if not math.isfinite(float(self.multiplier)) or self.multiplier < 0:
            raise ValueError("conditional multiplier must be finite and non-negative")
        if type(self.priority) is not int:
            raise ValueError("conditional priority must be an integer")
        if any(not isinstance(item, str) or not item.strip() for item in self.candidate_ids):
            raise ValueError("conditional candidate_ids must be non-empty strings")
        object.__setattr__(self, "candidate_ids", tuple(self.candidate_ids))


@dataclass(frozen=True)
class CandidateWeightTrace:
    candidate_id: str
    base_weight: float
    adjusted_weight: float
    probability: float
    eligible: bool
    selected: bool


@dataclass(frozen=True)
class WeightedChoiceResult:
    chosen_id: str
    seed: int
    draw: float
    trace: tuple[CandidateWeightTrace, ...]
    triggered_rules: tuple[str, ...]


def resolve_weighted_choice(
    candidates: tuple[WeightedCandidate, ...] | list[WeightedCandidate],
    *,
    seed: int,
    context: Mapping[str, Any] | None = None,
    rules: tuple[ConditionalRule, ...] | list[ConditionalRule] = (),
) -> WeightedChoiceResult:
    """Apply hard eligibility, then conditional soft multipliers, then seeded draw."""
    if type(seed) is not int:
        raise ValueError("choice seed must be an integer")
    if not isinstance(context or {}, Mapping):
        raise ValueError("choice context must be a mapping")
    ordered = tuple(sorted(candidates, key=lambda item: item.candidate_id))
    if not ordered:
        raise ValueError("at least one weighted candidate is required")
    ids = [item.candidate_id for item in ordered]
    if len(set(ids)) != len(ids):
        raise ValueError("candidate IDs must be unique")

    active = {item.candidate_id: float(item.weight) if item.eligible else 0.0 for item in ordered}
    if not any(item.eligible for item in ordered):
        raise ValueError("all candidates are blocked by hard eligibility constraints")

    context = context or {}
    triggered: list[str] = []
    for rule in sorted(rules, key=lambda item: (item.priority, item.rule_id)):
        if context.get(rule.context_key) != rule.context_equals:
            continue
        triggered.append(rule.rule_id)
        selected_ids = set(rule.candidate_ids)
        for item in ordered:
            if item.eligible and (not selected_ids or item.candidate_id in selected_ids):
                active[item.candidate_id] *= float(rule.multiplier)

    total = math.fsum(active.values())
    if not math.isfinite(total) or total <= 0:
        raise ValueError("conditional rules left no positive eligible probability mass")

    probabilities = {candidate_id: weight / total for candidate_id, weight in active.items()}
    draw = random.Random(seed).random()
    cursor = 0.0
    chosen_id = ""
    for item in ordered:
        cursor += probabilities[item.candidate_id]
        if draw < cursor:
            chosen_id = item.candidate_id
            break
    if not chosen_id:
        chosen_id = next(item.candidate_id for item in reversed(ordered) if probabilities[item.candidate_id] > 0)

    trace = tuple(
        CandidateWeightTrace(
            candidate_id=item.candidate_id,
            base_weight=float(item.weight),
            adjusted_weight=active[item.candidate_id],
            probability=probabilities[item.candidate_id],
            eligible=item.eligible,
            selected=item.candidate_id == chosen_id,
        )
        for item in ordered
    )
    return WeightedChoiceResult(chosen_id, seed, draw, trace, tuple(triggered))
