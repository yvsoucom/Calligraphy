"""Knowledge-driven artistic execution variation, independent of reference geometry.

This layer models controlled differences in rhythm and brush emphasis while
preserving semantic stroke order. Numeric factors are engineering abstractions,
not measured historical brush parameters.
"""
from __future__ import annotations

import random
from typing import Any

from real_calligraphy.semantic import validate_semantic_document
from real_calligraphy.execution.dynamics import simulate_brush_dynamics
from real_calligraphy.stroke_types import normalize_stroke_type

_STYLE_VARIATION = {
    "kaishu": 0.035, "xingshu": 0.085, "caoshu": 0.13,
    "lishu": 0.055, "zhuanshu": 0.025,
}
_STROKE_RHYTHM = {
    "dian": 0.88, "heng": 1.00, "shu": 1.04, "pie": 0.96,
    "na": 1.08, "ti": 0.82, "zhe": 1.12, "gou": 0.94,
    "heng_zhe": 1.10, "shu_zhe": 1.12, "heng_gou": 1.06,
    "shu_gou": 1.08, "heng_zhe_gou": 1.14, "heng_zhe_ti": 1.03,
    "heng_pie": 1.04, "pie_dian": 0.94, "pie_zhe": 1.08,
    "shu_wan_gou": 1.16, "xie_gou": 1.10, "wo_gou": 1.12,
    "heng_shu": 1.05,
}


def simulate_artistic_writing(
    document: dict[str, Any], *, seed: int = 42, variation: float = 1.0
) -> dict[str, Any]:
    """Add seeded artistic rhythm variation to a semantic brush-action simulation.

    Stroke identity and order come from semantic notation. Traditional knowledge
    supplies qualitative brush states. This layer adds bounded timing variation;
    it never reads reference SVGs, raster contours, grids, or trajectories.
    """
    validate_semantic_document(document)
    if not isinstance(seed, int):
        raise TypeError("seed must be an integer")
    if not isinstance(variation, (int, float)) or not 0.0 <= float(variation) <= 2.0:
        raise ValueError("variation must be between 0 and 2")

    result = simulate_brush_dynamics(document)
    rng = random.Random(seed)
    style = document["style"]
    envelope = _STYLE_VARIATION[style] * float(variation)
    clock = 0.0

    for index, stroke_result in enumerate(result["strokes"]):
        semantic_stroke = document["strokes"][index]
        stroke_id = normalize_stroke_type(semantic_stroke["stroke_type"])
        nominal = _STROKE_RHYTHM.get(stroke_id, 1.0)
        random_factor = 1.0 + rng.uniform(-envelope, envelope)
        role = semantic_stroke.get("role", "unspecified").lower()
        role_factor = 0.97 if any(
            token in role for token in ("principal", "main", "主笔", "主横", "主竖")
        ) else 1.0
        stroke_factor = nominal * random_factor * role_factor
        stroke_result["rhythm"] = {
            "nominal_stroke_weight": nominal,
            "seeded_variation_factor": round(random_factor, 5),
            "role_stability_factor": role_factor,
            "applied_duration_factor": round(stroke_factor, 5),
            "variation_source": "script_profile_and_seeded_artistic_variation",
        }
        for event in stroke_result["events"]:
            duration = float(event["duration"]) * stroke_factor
            event["start"] = round(clock, 3)
            event["duration"] = round(duration, 3)
            event["end"] = round(clock + duration, 3)
            event["artistic_intent"] = {
                "phase": event["phase"],
                "pressure": event["pressure_state"],
                "tip_control": event["tip_state"],
                "tempo_factor": round(stroke_factor, 5),
            }
            clock += duration

    result["simulation_version"] = "artistic-writing-1.0"
    result["relative_action_clock"]["total"] = round(clock, 3)
    result["artistic_variation"] = {
        "seed": seed,
        "variation_strength": float(variation),
        "style_envelope": envelope,
        "deterministic": True,
        "geometry_used": False,
        "reference_geometry_used": False,
    }
    result["generation_basis"] = (
        "traditional_calligraphy_knowledge_plus_semantic_character_plan"
    )
    result["output_kind"] = "artistic_brush_execution_simulation"
    result["rendering_status"] = "non_geometric_execution_simulation"
    result["calibration_status"] = (
        "qualitative_knowledge_model_with_engineering_rhythm_variation; "
        "not_empirically_calibrated"
    )
    return result
