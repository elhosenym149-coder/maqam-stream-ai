"""Small, explicit maqam knowledge seed for the first vertical slice.

Intervals are cents above the tonic. These values are starter approximations,
not a substitute for a reviewed regional/tuning-specific maqam knowledge base.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class MaqamDefinition:
    maqam_id: str
    name: str
    intervals_cents: tuple[int, ...]
    review_status: str = "starter_unreviewed"
    notes: str = "Approximate equal/quarter-tone cent values; review by a maqam specialist."


MAQAM_SEED: dict[str, MaqamDefinition] = {
    "nahawand": MaqamDefinition("nahawand", "Nahawand", (0, 200, 300, 500, 700, 800, 1000)),
    "rast": MaqamDefinition("rast", "Rast", (0, 200, 350, 500, 700, 900, 1050)),
    "bayati": MaqamDefinition("bayati", "Bayati", (0, 150, 300, 500, 700, 850, 1000)),
    "hijaz": MaqamDefinition("hijaz", "Hijaz", (0, 100, 400, 500, 700, 800, 1100)),
    "kurd": MaqamDefinition("kurd", "Kurd", (0, 100, 300, 500, 700, 800, 1000)),
    "ajam": MaqamDefinition("ajam", "Ajam", (0, 200, 400, 500, 700, 900, 1100)),
    "saba": MaqamDefinition("saba", "Saba", (0, 150, 300, 450, 700, 800, 1000)),
}


def get_maqam(maqam_id: str) -> MaqamDefinition:
    key = maqam_id.strip().lower().replace(" ", "_")
    try:
        return MAQAM_SEED[key]
    except KeyError as exc:
        known = ", ".join(sorted(MAQAM_SEED))
        raise ValueError(f"Unknown maqam '{maqam_id}'. Available seed maqamat: {known}") from exc
