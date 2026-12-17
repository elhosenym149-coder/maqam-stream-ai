"""Input contract and validation for generation briefs."""
from dataclasses import dataclass
import json
from pathlib import Path


@dataclass(frozen=True)
class Section:
    name: str
    bars: int
    energy: float


@dataclass(frozen=True)
class MusicalBrief:
    title: str
    tempo_bpm: int
    numerator: int
    denominator: int
    root_midi: int
    maqam: str
    style: tuple[str, ...]
    sections: tuple[Section, ...]
    roles: tuple[str, ...]
    seed: int = 17


ALLOWED_ROLES = {"melody", "bass", "harmony", "drums"}


def parse_brief(data: dict) -> MusicalBrief:
    if not isinstance(data, dict):
        raise ValueError("musical brief must be a JSON object")
    if data.get("schema_version", "0.1") != "0.1":
        raise ValueError("Unsupported schema_version; expected 0.1")
    try:
        tempo = int(data.get("tempo_bpm", 0))
    except (TypeError, ValueError) as exc:
        raise ValueError("tempo_bpm must be an integer") from exc
    if not 30 <= tempo <= 300:
        raise ValueError("tempo_bpm must be between 30 and 300")
    meter = data.get("meter") or {}
    if not isinstance(meter, dict):
        raise ValueError("meter must be an object")
    try:
        numerator = int(meter.get("numerator", 0))
        denominator = int(meter.get("denominator", 0))
    except (TypeError, ValueError) as exc:
        raise ValueError("meter numerator and denominator must be integers") from exc
    if not 1 <= numerator <= 32 or denominator not in {1, 2, 4, 8, 16}:
        raise ValueError("meter must have numerator 1..32 and denominator 1, 2, 4, 8, or 16")
    tonal = data.get("tonal_center") or {}
    if not isinstance(tonal, dict):
        raise ValueError("tonal_center must be an object")
    try:
        root = int(tonal.get("midi_note", 60))
    except (TypeError, ValueError) as exc:
        raise ValueError("tonal_center.midi_note must be an integer") from exc
    if not 0 <= root <= 127:
        raise ValueError("tonal_center.midi_note must be 0..127")
    maqam = str(data.get("maqam", "")).strip()
    if not maqam:
        raise ValueError("maqam is required")
    sections_data = data.get("sections")
    if not isinstance(sections_data, list) or not sections_data:
        raise ValueError("sections must be a non-empty array")
    sections = []
    for index, item in enumerate(sections_data):
        if not isinstance(item, dict):
            raise ValueError(f"section {index} must be an object")
        name = str(item.get("name", "")).strip()
        try:
            bars = int(item.get("bars", 0))
            energy = float(item.get("energy", 0.5))
        except (TypeError, ValueError) as exc:
            raise ValueError(f"section {index} has invalid bars or energy") from exc
        if not name or not 1 <= bars <= 256:
            raise ValueError("each section needs a name and bars between 1 and 256")
        if not 0.0 <= energy <= 1.0:
            raise ValueError(f"section '{name}' energy must be between 0 and 1")
        sections.append(Section(name, bars, energy))
    roles_data = data.get("roles", ["melody", "bass", "harmony", "drums"])
    if not isinstance(roles_data, list) or any(not isinstance(x, str) for x in roles_data):
        raise ValueError("roles must be an array of role names")
    roles = tuple(dict.fromkeys(x.lower() for x in roles_data))
    unknown = set(roles) - ALLOWED_ROLES
    if unknown:
        raise ValueError(f"Unknown roles: {', '.join(sorted(unknown))}")
    if not roles:
        raise ValueError("at least one role is required")
    style_data = data.get("style", [])
    if not isinstance(style_data, list):
        raise ValueError("style must be an array")
    try:
        seed = int(data.get("seed", 17))
    except (TypeError, ValueError) as exc:
        raise ValueError("seed must be an integer") from exc
    return MusicalBrief(
        title=str(data.get("title", "MAQAM Stream arrangement")),
        tempo_bpm=tempo,
        numerator=numerator,
        denominator=denominator,
        root_midi=root,
        maqam=maqam,
        style=tuple(str(x) for x in style_data),
        sections=tuple(sections),
        roles=roles,
        seed=seed,
    )


def load_brief(path: str | Path) -> MusicalBrief:
    with Path(path).open("r", encoding="utf-8") as handle:
        return parse_brief(json.load(handle))
