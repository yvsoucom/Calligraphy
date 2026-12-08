"""A new semantic brush-action engine independent of the legacy trajectory renderer.

This engine translates documented calligraphy concepts into ordered action
intents. It does not pretend to infer a historically accurate centerline or
produce an image. Geometry realization is a separate future backend.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

from real_calligraphy.knowledge import build_execution_guidance

_STYLE_ACTIONS = {
    "kaishu": {
        "movement": "articulated_and_controlled",
        "connections": "preserve_stroke_separation_unless_the_selected_model_says_otherwise",
        "priority": ["clear_entry", "controlled_travel", "legible_turn", "intentional_finish"],
    },
    "lishu": {
        "movement": "structured_with_model_dependent_horizontal_emphasis",
        "connections": "normally_keep_stroke_identity_clear",
        "priority": ["stroke_identity", "horizontal_character", "wave_or_flourish_when_attested", "balanced_structure"],
    },
    "zhuanshu": {
        "movement": "continuous_and_deliberate_with_historical_model_constraints",
        "connections": "do_not_add_running_script_ligatures",
        "priority": ["line_continuity", "controlled_curves", "consistent_line_character", "formal_structure"],
    },
    "xingshu": {
        "movement": "flowing_with_selective_abbreviation_and_connection",
        "connections": "connections_must_be_justified_by_the_chosen_exemplar",
        "priority": ["gesture_continuity", "variable_tempo", "selective_lifting", "readable_structure"],
    },
    "caoshu": {
        "movement": "highly_abbreviated_and_gesture_driven_under_script_conventions",
        "connections": "allow_model_specific_continuity_but_preserve_legible_cursive_conventions",
        "priority": ["abbreviation_convention", "gesture_sequence", "rhythm", "whole_character_energy"],
    },
}

_PHASES = (
    ("prepare", "凌空取势", "prepare_direction_and_intended_force"),
    ("entry", "起笔", "apply_the_selected_entry_method"),
    ("travel", "行笔", "coordinate_brush_axis_and_lift_press_actions"),
    ("turn", "转折", "execute_the_selected_square_fold_or_rounded_turn"),
    ("exit", "收笔", "apply_the_selected_finish_method"),
    ("release", "离纸", "release_contact_and_preserve_intended_follow_through"),
)


def compile_brush_actions(document: dict[str, Any]) -> dict[str, Any]:
    """Compile semantic notation into brush-action intents without coordinates."""
    from real_calligraphy.semantic import validate_semantic_document

    validate_semantic_document(document)
    style = document["style"]
    actions = []
    for index, stroke in enumerate(document["strokes"], start=1):
        guidance = build_execution_guidance(
            style,
            stroke_type=stroke["stroke_type"],
            tradition=document.get("tradition"),
        )
        explicit = deepcopy(stroke.get("brushwork", {}))
        phases = []
        for phase_id, phase_zh, default_intent in _PHASES:
            intent = explicit.get(phase_id)
            if intent is None:
                aliases = {"entry": "entry", "travel": "travel", "turn": "turn", "exit": "exit"}
                intent = explicit.get(aliases.get(phase_id, ""), default_intent)
            phases.append({
                "phase": phase_id,
                "phase_zh": phase_zh,
                "intent": intent,
                "origin": "author_semantics" if phase_id in explicit else "general_action_scaffold",
            })
        actions.append({
            "stroke_order": index,
            "stroke_type": stroke["stroke_type"],
            "role": stroke.get("role", "unspecified"),
            "phases": phases,
            "expert_knowledge": guidance,
            "connection_intent": stroke.get("connection", "disconnected"),
        })
    return {
        "engine": "semantic_brush_action_engine_v1",
        "style": style,
        "tradition": document.get("tradition"),
        "style_execution_principles": deepcopy(_STYLE_ACTIONS[style]),
        "actions": actions,
        "coordinates_required": False,
        "output_kind": "brush_action_plan",
        "image_rendered": False,
        "evidence_status": "expert_knowledge_interpreted; exemplar_validation_required",
    }
