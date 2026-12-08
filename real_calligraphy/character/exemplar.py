"""Build evidence-aware, exemplar-conditioned character profiles.

The profile combines observed SVG shape evidence with documented script knowledge.
It does not equate SVG paths with brush strokes or invent a stroke sequence.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

from real_calligraphy.knowledge import (
    build_execution_guidance,
    get_brushwork_knowledge,
    get_script_knowledge,
)

_STYLE_ALIASES = {"lishu_alternate": "lishu"}


def build_exemplar_profile(glyph_analysis: dict[str, Any]) -> dict[str, Any]:
    """Combine one analysed SVG glyph with expert script constraints."""
    if not isinstance(glyph_analysis, dict):
        raise TypeError("glyph_analysis must be a dictionary")
    source = glyph_analysis.get("source") or {}
    style_raw = source.get("style")
    style = _STYLE_ALIASES.get(style_raw, style_raw)
    if style not in ("kaishu", "xingshu", "caoshu", "lishu", "zhuanshu"):
        raise ValueError(f"SVG reference has no supported script style: {style_raw!r}")

    script = get_script_knowledge(style)
    guidance = build_execution_guidance(style)
    brushwork = get_brushwork_knowledge()
    path_features = deepcopy(glyph_analysis.get("path_shape_features", []))
    path_records = glyph_analysis.get("paths", [])
    if len(path_features) != len(path_records):
        raise ValueError("path feature count does not match SVG path records")

    components = []
    for index, feature in enumerate(path_features):
        path_record = path_records[index]
        components.append({
            "visual_unit_id": f"svg_path_{index + 1}",
            "svg_path_id": path_record.get("id"),
            "shape_features": feature,
            "semantic_identity": "unassigned",
            "is_brush_stroke": None,
            "interpretation_status": "observed_vector_path_only",
        })

    return {
        "profile_version": "exemplar-profile-1.0",
        "character": source.get("character") or glyph_analysis.get("character"),
        "file": glyph_analysis.get("file"),
        "sha256": glyph_analysis.get("sha256"),
        "script": style,
        "script_name_zh": script["name_zh"],
        "reference_tradition": source.get("reference_tradition"),
        "source_metadata": deepcopy(source),
        "visual_observations": {
            "viewBox": glyph_analysis.get("viewBox"),
            "aggregate_bounds": glyph_analysis.get("aggregate_bounds"),
            "shape_descriptor": deepcopy(glyph_analysis.get("shape_descriptor", {})),
            "path_components": components,
            "path_spatial_relations": deepcopy(glyph_analysis.get("path_spatial_relations", [])),
            "pairwise_comparison_basis": "visible vector contours only",
        },
        "expert_script_constraints": {
            "historical_note": script.get("historical_note"),
            "tradition_variants": deepcopy(script.get("tradition_variants", [])),
            "visual_character": deepcopy(script.get("visual_character", [])),
            "brushwork_emphasis": deepcopy(script.get("brushwork_emphasis", [])),
            "stroke_behavior": deepcopy(script.get("stroke_behavior", [])),
            "connection_policy": script.get("connection_policy"),
            "structure_principles": deepcopy(script.get("structure_principles", [])),
            "not_to_assume": deepcopy(script.get("not_to_assume", [])),
            "source_refs": deepcopy(script.get("source_refs", [])),
            "validation_status": script.get("validation_status"),
        },
        "brush_action_vocabulary": {
            "phases": deepcopy(brushwork["movement_phases"]["phases"]),
            "brush_control": deepcopy(brushwork["brush_control"]),
            "execution_guidance": guidance,
        },
        "inference_boundary": {
            "svg_path_equals_brush_stroke": False,
            "stroke_order_inferred": False,
            "brush_centerline_inferred": False,
            "pressure_or_tip_angle_inferred": False,
            "historical_hand_reconstructed": False,
            "observed_data": "digital vector contours and their spatial relations",
            "expert_interpretation": "script-family constraints and brushwork vocabulary",
            "unresolved": "semantic stroke segmentation and exemplar-specific brush-action sequence",
        },
        "profile_status": "exemplar_conditioned_visual_profile_ready_for_semantic_interpretation",
    }


def build_exemplar_profiles(reference_report: dict[str, Any]) -> dict[str, Any]:
    """Build profiles for every glyph in an SVG analysis report."""
    glyphs = reference_report.get("glyphs")
    if not isinstance(glyphs, list):
        raise ValueError("reference report must contain a glyphs list")
    profiles = [build_exemplar_profile(glyph) for glyph in glyphs]
    return {
        "collection_version": "exemplar-profile-collection-1.0",
        "character": profiles[0]["character"] if profiles else None,
        "profile_count": len(profiles),
        "profiles": profiles,
        "coverage": sorted({profile["script"] for profile in profiles}),
        "validation_status": "visual_profile_and_expert_constraints_only; no_stroke_sequence_claim",
    }
