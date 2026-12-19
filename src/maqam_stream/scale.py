"""Source-backed scale/maqam pitch tables with explicit review gating."""
from __future__ import annotations

from dataclasses import dataclass
import math

from .source_adapters import AdaptedKnowledge


@dataclass(frozen=True)
class ScaleDefinition:
    scale_id: str
    name: str
    cents_with_octave: tuple[int | float, ...]
    microtonal: bool
    review_status: str
    production_eligible: bool
    source_record_id: str
    verify_source: object = None
    todo_source: object = None

    def __post_init__(self) -> None:
        if not self.scale_id.strip() or not self.name.strip():
            raise ValueError("scale_id and name are required")
        cents = self.cents_with_octave
        if len(cents) < 4:
            raise ValueError("scale must contain at least three degrees and an octave endpoint")
        if any(
            isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(value) or not 0 <= value <= 1200
            for value in cents
        ):
            raise ValueError("scale cents must be finite numeric values in [0, 1200]")
        if cents[0] != 0 or cents[-1] != 1200:
            raise ValueError("scale must explicitly begin at 0 cents and end at 1200 cents")
        if any(left >= right for left, right in zip(cents, cents[1:])):
            raise ValueError("scale cents must be strictly increasing")
        if type(self.microtonal) is not bool or type(self.production_eligible) is not bool:
            raise ValueError("microtonal and production_eligible must be booleans")

    @property
    def pitch_class_cents(self) -> tuple[int | float, ...]:
        """Degree offsets excluding the explicit octave endpoint."""
        return self.cents_with_octave[:-1]


@dataclass(frozen=True)
class ScalePitchTable:
    scale_id: str
    root_midi: int
    pitches_cents: tuple[int | float, ...]
    source_record_id: str
    review_status: str
    production_eligible: bool


def adapt_scale_definition(
    record: AdaptedKnowledge,
    *,
    require_production: bool = True,
) -> ScaleDefinition:
    if record.category != "maqam" or not record.normalized_fields:
        raise ValueError("record is not an adapted maqam/scale source")
    if record.normalized_fields.get("record_type") != "maqam_scale_source":
        raise ValueError("record does not contain a normalized source-scale profile")
    if require_production and not record.production_eligible:
        raise ValueError(
            f"scale {record.source_stable_id!r} is not production eligible: "
            + "; ".join(record.warnings)
        )
    cents = record.normalized_fields.get("scale_cents_source")
    if not isinstance(cents, list):
        raise ValueError("source scale must provide a cents array")
    microtonal = record.normalized_fields.get("microtonal_source", False)
    if type(microtonal) is not bool:
        raise ValueError("source scale microtonal flag must be a boolean")
    return ScaleDefinition(
        scale_id=record.source_stable_id or record.knowledge_id,
        name=record.display_name,
        cents_with_octave=tuple(cents),
        microtonal=microtonal,
        review_status=record.review_status,
        production_eligible=record.production_eligible,
        source_record_id=record.knowledge_id,
        verify_source=record.normalized_fields.get("verify_source"),
        todo_source=record.normalized_fields.get("todo_source"),
    )


def build_scale_pitch_table(
    scale: ScaleDefinition,
    root_midi: int,
    *,
    octaves: int = 1,
    require_production: bool = True,
) -> ScalePitchTable:
    """Expand explicit cents degrees from a MIDI root without rounding microtones."""
    if require_production and not scale.production_eligible:
        raise ValueError(f"scale {scale.scale_id!r} is not production eligible")
    if type(root_midi) is not int or not 0 <= root_midi <= 127:
        raise ValueError("root_midi must be an integer in [0, 127]")
    if type(octaves) is not int or octaves < 1:
        raise ValueError("octaves must be a positive integer")
    root_cents = root_midi * 100
    pitches: list[int | float] = []
    for octave in range(octaves):
        pitches.extend(root_cents + octave * 1200 + value for value in scale.pitch_class_cents)
    pitches.append(root_cents + octaves * 1200)
    if pitches[-1] > 12700:
        raise ValueError("scale pitch table exceeds MIDI pitch range")
    return ScalePitchTable(
        scale.scale_id, root_midi, tuple(pitches),
        scale.source_record_id, scale.review_status, scale.production_eligible,
    )
