"""Qualitative brush-dynamics simulation driven by documented calligraphy knowledge.

This module simulates an ordered sequence of brush-contact states. It deliberately
does not invent pixel coordinates, centerlines, polygons, or measured velocities.
Relative durations and state labels are engineering abstractions, not measured
historical constants.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

from real_calligraphy.knowledge import build_execution_guidance
from real_calligraphy.semantic import validate_semantic_document

_STYLE_DYNAMICS = {
    "kaishu": {"tempo": "measured", "articulation": "distinct", "default_pressure": "controlled"},
    "lishu": {"tempo": "measured", "articulation": "distinct_with_model_dependent_wave", "default_pressure": "controlled_modulation"},
    "zhuanshu": {"tempo": "deliberate", "articulation": "continuous_line_control", "default_pressure": "comparatively_even_but_not_constant"},
    "xingshu": {"tempo": "flowing", "articulation": "selective_continuity", "default_pressure": "responsive"},
    "caoshu": {"tempo": "gesture_driven", "articulation": "conventional_abbreviation_and_continuity", "default_pressure": "highly_responsive"},
}

# These are relative action weights for a reproducible simulation clock. They
# are not empirical stroke durations and should not be read as universal rules.
_BASE_PHASE_WEIGHT = {
    "prepare": 0.35, "entry": 0.8, "travel": 1.6,
    "turn": 0.55, "exit": 0.7, "release": 0.25,
}
_STYLE_WEIGHT = {
    "kaishu": 1.0, "lishu": 1.0, "zhuanshu": 1.15,
    "xingshu": 0.82, "caoshu": 0.68,
}
_STROKE_DIRECTION = {
    "dian": "point_gesture", "heng": "horizontal", "shu": "vertical",
    "pie": "down_left", "na": "down_right", "ti": "upward",
    "zhe": "direction_change", "gou": "hooked_finish",
    "heng_zhe": "horizontal_then_fold", "shu_zhe": "vertical_then_fold",
    "heng_gou": "horizontal_then_hook", "shu_gou": "vertical_then_hook",
    "heng_zhe_gou": "horizontal_fold_then_hook",
    "heng_zhe_ti": "horizontal_fold_then_rising",
    "heng_pie": "horizontal_then_down_left", "pie_dian": "down_left_then_point",
    "pie_zhe": "down_left_then_fold", "shu_wan_gou": "vertical_curve_then_hook",
    "xie_gou": "oblique_curve_then_hook", "wo_gou": "low_curve_then_hook",
    "heng_shu": "horizontal_then_vertical",
}

def _pressure_for(style: str, stroke_id: str, phase: str) -> str:
    if phase in ("prepare", "release"):
        return "no_contact"
    if phase == "entry":
        return "light_contact_then_establish"
    if phase == "travel":
        if style == "lishu" and stroke_id == "heng":
            return "controlled_modulation; wave_flourish_only_if_exemplar_supports"
        if style == "zhuanshu":
            return "comparatively_even_contact"
        if style in ("xingshu", "caoshu"):
            return "responsive_lift_and_press"
        return "controlled_body_pressure"
    if phase == "turn":
        return "adjust_contact_and_tip_for_turn"
    if phase == "exit":
        return "reduce_or_redirect_pressure_for_finish"
    return "context_dependent"

def _tip_for(style: str, phase: str) -> str:
    if phase in ("prepare", "release"):
        return "not_in_contact"
    if style == "zhuanshu":
        return "favor_centered_tip_control"
    if style in ("xingshu", "caoshu"):
        return "responsive_center_or_side_tip_as_model_requires"
    return "controlled_tip_alignment"

def simulate_brush_dynamics(document: dict[str, Any]) -> dict[str, Any]:
    """Produce a deterministic qualitative action simulation from semantic strokes."""
    validate_semantic_document(document)
    style = document["style"]
    dynamics = deepcopy(_STYLE_DYNAMICS[style])
    simulated_strokes = []
    clock = 0.0

    for index, stroke in enumerate(document["strokes"], start=1):
        guidance = build_execution_guidance(
            style, stroke_type=stroke["stroke_type"], tradition=document.get("tradition")
        )
        # Resolve the semantic stroke name to the stable taxonomy identity.
        # Unknown stroke names fail explicitly rather than receiving a guessed path.
        from real_calligraphy.stroke_types import normalize_stroke_type
        stroke_id = normalize_stroke_type(stroke["stroke_type"])
        explicit = deepcopy(stroke.get("brushwork", {}))
        connection = stroke.get("connection", "disconnected")
        events = []
        for phase in ("prepare", "entry", "travel", "turn", "exit", "release"):
            if phase == "turn" and stroke_id not in {
                "zhe", "heng_zhe", "shu_zhe", "heng_gou", "shu_gou",
                "heng_zhe_gou", "heng_zhe_ti", "heng_pie", "pie_zhe",
                "shu_wan_gou", "xie_gou", "wo_gou", "heng_shu",
            }:
                continue
            weight = _BASE_PHASE_WEIGHT[phase] * _STYLE_WEIGHT[style]
            if phase == "travel" and style in ("xingshu", "caoshu"):
                weight *= 1.0 if connection == "disconnected" else 0.88
            event = {
                "phase": phase,
                "start": round(clock, 3),
                "duration": round(weight, 3),
                "end": round(clock + weight, 3),
                "brush_contact": phase not in ("prepare", "release"),
                "pressure_state": explicit.get(phase, _pressure_for(style, stroke_id, phase)),
                "tip_state": _tip_for(style, phase),
                "direction_intent": _STROKE_DIRECTION.get(stroke_id, "stroke_specific_direction"),
                "connection_intent": connection,
                "source_of_intent": "author_semantics" if phase in explicit else "knowledge_rule_interpretation",
            }
            events.append(event)
            clock += weight
        simulated_strokes.append({
            "stroke_order": index,
            "stroke_type": stroke["stroke_type"],
            "stroke_id": stroke_id,
            "role": stroke.get("role", "unspecified"),
            "events": events,
            "expert_guidance": guidance,
        })

    return {
        "simulation_version": "brush-dynamics-1.0",
        "character": document["character"],
        "script": style,
        "tradition": document.get("tradition"),
        "script_dynamics": dynamics,
        "strokes": simulated_strokes,
        "relative_action_clock": {"unit": "relative_action_units", "total": round(clock, 3)},
        "geometry_required_from_author": False,
        "coordinates_generated": False,
        "image_rendered": False,
        "calibration_status": "qualitative_knowledge_model_not_empirically_calibrated",
        "validation_status": "requires_review_against_named_exemplars",
    }
