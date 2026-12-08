"""Relational character-structure decisions without geometric templates.

This module turns documented component relationships and script knowledge into
qualitative composition constraints. It intentionally does not calculate
coordinates, grids, bounding boxes, or stroke trajectories. Missing structural
evidence remains unresolved instead of being guessed from a glyph outline.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

from real_calligraphy.knowledge import get_script_knowledge

_RELATION_ALIASES = {
    "left_right": "left_right",
    "左右": "left_right",
    "left-right": "left_right",
    "top_bottom": "top_bottom",
    "上下": "top_bottom",
    "top-bottom": "top_bottom",
    "enclosing": "enclosing",
    "半包围": "enclosing",
    "全包围": "enclosing",
    "surrounding": "enclosing",
    "single_block": "single_block",
    "独体": "single_block",
    "complex_single_block": "single_block",
    "multi_component": "multi_component",
    "多部件": "multi_component",
    "三部件": "multi_component",
    "left_center_right": "left_center_right",
    "左中右": "left_center_right",
    "top_middle_bottom": "top_middle_bottom",
    "上中下": "top_middle_bottom",
}

_STYLE_RULES = {
    "kaishu": {
        "priority": "articulated_structure_and_stable_lively_balance",
        "connection": "preserve_explicit_stroke_separation_unless_notated",
        "weight": "differentiate_principal_and_supporting_strokes",
    },
    "xingshu": {
        "priority": "flow_balanced_with_character_legibility",
        "connection": "honor_explicit_visible_implied_or_disconnected_links",
        "weight": "coordinate_neighboring_strokes_by_momentum",
    },
    "caoshu": {
        "priority": "recognized_abbreviation_and_continuous_gesture",
        "connection": "require_model_supported_cursive_conventions",
        "weight": "permit_expressive_rhythm_without_losing_identity",
    },
    "lishu": {
        "priority": "horizontal_rhythm_and_model_specific_expansion",
        "connection": "retain_clerical_stroke_articulation",
        "weight": "balance_horizontal_emphasis_with_vertical_support",
    },
    "zhuanshu": {
        "priority": "coherent_enclosure_and_even_but_lively_line_rhythm",
        "connection": "do_not_add_running_style_ligatures",
        "weight": "maintain_consistent_line_character_without_mechanical_uniformity",
    },
}

def compile_character_structure(document: dict[str, Any]) -> dict[str, Any]:
    """Compile qualitative structure metadata into script-aware decisions."""
    if not isinstance(document, dict):
        raise TypeError("semantic document must be a dictionary")
    character = document.get("character")
    style = document.get("style")
    if not isinstance(character, str) or not character:
        raise ValueError("document requires a character")
    if style not in _STYLE_RULES:
        raise ValueError(f"unsupported script style: {style}")

    source = deepcopy(document.get("structure") or {})
    raw_type = source.get("structure_type") or source.get("type")
    relation = _RELATION_ALIASES.get(raw_type, "unresolved")
    components = source.get("components") or []
    if not isinstance(components, list):
        raise TypeError("structure.components must be a list")

    named_components = []
    for index, component in enumerate(components):
        if isinstance(component, str):
            named_components.append({"id": f"component_{index + 1}", "description": component})
        elif isinstance(component, dict):
            named_components.append({
                "id": component.get("label") or component.get("id") or f"component_{index + 1}",
                "description": component.get("description", ""),
            })
        else:
            raise TypeError(f"component {index} must be a string or object")

    relation_rules = {
        "left_right": [
            "coordinate_primary_and_secondary_components",
            "preserve_inter_component_breathing_space",
            "balance_width_without_forcing_equal_component_sizes",
        ],
        "left_center_right": [
            "coordinate_three_component_rhythm",
            "preserve_center_component_legibility",
            "balance_outer_components_around_the_center",
        ],
        "top_bottom": [
            "coordinate_upper_and_lower_component_weight",
            "preserve_vertical_breathing_space",
            "avoid_mechanical_equal_height",
        ],
        "top_middle_bottom": [
            "coordinate_three_level_vertical_rhythm",
            "preserve_middle_component_clarity",
            "balance_upper_and_lower_visual_weight",
        ],
        "enclosing": [
            "maintain_coherence_between_enclosing_and_enclosed_forms",
            "preserve_opening_or_closure_as_required_by_the_character",
            "avoid_collisions_between_boundary_and_internal_strokes",
        ],
        "single_block": [
            "preserve_internal_structural_cohesion",
            "coordinate_interlocking_strokes_and_negative_space",
            "avoid_forcing_an_unverified_component_decomposition",
        ],
        "multi_component": [
            "preserve_component_identity",
            "coordinate_component_rhythm_and_visual_weight",
            "avoid_assuming_a_fixed_left_right_or_top_bottom_layout",
        ],
    }
    rules = relation_rules.get(relation, [
        "obtain_source_backed_component_relationship_before_layout",
        "do_not_infer_component_positions_from_reference_geometry",
    ])
    knowledge = get_script_knowledge(style)
    stroke_roles = []
    for index, stroke in enumerate(document.get("strokes") or []):
        role = stroke.get("role", "unspecified") if isinstance(stroke, dict) else "unspecified"
        stroke_roles.append({
            "stroke_order": index + 1,
            "role": role,
            "structural_priority": (
                "principal" if any(token in role.lower()
                                   for token in ("principal", "main", "主笔", "主横", "主竖"))
                else "supporting_or_unresolved"
            ),
        })

    unresolved = []
    if relation == "unresolved":
        unresolved.append("component_relationship")
    if relation in ("left_right", "left_center_right", "top_bottom",
                    "top_middle_bottom", "multi_component") and len(named_components) < 2:
        unresolved.append("component_inventory")
    if relation == "single_block" and not named_components:
        unresolved.append("internal_component_analysis")

    return {
        "structure_plan_version": "relational-structure-1.0",
        "character": character,
        "style": style,
        "structural_relation": relation,
        "components": named_components,
        "composition_decisions": rules,
        "script_decisions": deepcopy(_STYLE_RULES[style]),
        "script_structure_principles": deepcopy(knowledge["structure_principles"]),
        "stroke_role_priorities": stroke_roles,
        "evidence_status": source.get(
            "analysis_status", "qualitative_structure_requires_character_specific_review"
        ),
        "unresolved_requirements": unresolved,
        "geometry_used": False,
        "reference_geometry_used": False,
        "coordinates_generated": False,
        "layout_status": (
            "qualitative_constraints_ready"
            if not unresolved else "partial_constraints_requires_more_structural_evidence"
        ),
        "source_policy": "semantic_component_relationships_and_traditional_script_knowledge_only",
    }
