"""Source-grounded master style profiles for exploratory rendering.

Values are visual hypotheses, not recovered physical brush measurements.
"""
from __future__ import annotations

_PROFILES = {
    "he_shaoji_kong_zhou": {
        "benchmark_id": "lishu_he_shaoji_kong_zhou_stele_1860",
        "script": "lishu",
        "overrides": {
            "width": 1.16,
            "curve": 0.09,
            "spread": 0.18,
            "taper": 0.14,
            "turn": "deliberate_corner",
            "turn_gain": 0.12,
            "pressure": 0.16,
            "ink": 0.24,
            "horizontal_width_multiplier": 1.12,
            "diagonal_width_multiplier": 1.04,
            "rightward_shear": 0.035,
        },
    }
}


def get_master_style_profile(
    profile_id: str, overrides: dict | None = None
) -> dict:
    """Return a defensive copy of a named, qualitative master-style profile."""
    try:
        profile = _PROFILES[profile_id]
    except KeyError as exc:
        raise ValueError(f"unknown master style profile: {profile_id}") from exc
    selected = dict(profile["overrides"])
    bounds = {
        "width": (1.0, 1.3),
        "horizontal_width_multiplier": (1.0, 1.25),
        "rightward_shear": (0.0, 0.07),
        "ink": (0.12, 0.32),
        "pressure": (0.08, 0.24),
        "turn_gain": (0.05, 0.18),
    }
    if overrides is not None:
        if not isinstance(overrides, dict):
            raise TypeError("master profile overrides must be a dictionary")
        for key, value in overrides.items():
            if key not in bounds:
                raise ValueError(f"master profile parameter is not tunable: {key}")
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"master profile parameter {key} must be numeric")
            lower, upper = bounds[key]
            if not lower <= float(value) <= upper:
                raise ValueError(
                    f"master profile parameter {key} must be between {lower} and {upper}"
                )
            selected[key] = float(value)
    return {
        "benchmark_id": profile["benchmark_id"],
        "script": profile["script"],
        "overrides": selected,
    }


def available_master_style_profiles() -> tuple[str, ...]:
    return tuple(sorted(_PROFILES))
