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


def get_master_style_profile(profile_id: str) -> dict:
    """Return a defensive copy of a named, qualitative master-style profile."""
    try:
        profile = _PROFILES[profile_id]
    except KeyError as exc:
        raise ValueError(f"unknown master style profile: {profile_id}") from exc
    return {
        "benchmark_id": profile["benchmark_id"],
        "script": profile["script"],
        "overrides": dict(profile["overrides"]),
    }


def available_master_style_profiles() -> tuple[str, ...]:
    return tuple(sorted(_PROFILES))
