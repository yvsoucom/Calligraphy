"""Procedural relational layout from component and topological stroke semantics.

The solver uses reviewed component order and semantic role categories. It does
not consume glyph outlines, raster images, SVG paths, grids, or authored points.
Normalized positions are generated as internal execution parameters; they are
not source geometry and are not a claim of expert-authentic reconstruction.
"""
from __future__ import annotations

from typing import Any

_VERTICAL_POSITION = {"upper": 0.24, "middle": 0.50, "lower": 0.76}
_HORIZONTAL_POSITION = {"left": 0.22, "center": 0.50, "right": 0.78}


def _role_tokens(role: Any) -> set[str]:
    text = str(role or "").lower().replace("-", "_").replace(" ", "_")
    tokens = set(text.split("_"))
    aliases = {
        "上": "upper", "下": "lower", "左": "left", "右": "right",
        "中": "middle", "內": "inner", "内": "inner",
    }
    tokens.update(aliases[token] for token in list(tokens) if token in aliases)
    return tokens


def _local_axis(tokens: set[str], axis: str) -> str | None:
    if axis == "vertical":
        if tokens & {"upper", "top", "head"}:
            return "upper"
        if tokens & {"lower", "bottom", "foot"}:
            return "lower"
        if tokens & {"middle", "center", "central"}:
            return "middle"
    else:
        if "left" in tokens:
            return "left"
        if "right" in tokens:
            return "right"
        if tokens & {"inner", "interior", "center", "central"}:
            return "center"
    return None


def compile_procedural_layout(document: dict[str, Any]) -> dict[str, Any]:
    """Compile semantic component membership and role categories into hints."""
    character = document["character"]
    style = document["style"]
    structure = document.get("structure") or {}
    relation = structure.get("structure_type") or structure.get("type") or "unresolved"
    components = structure.get("components") or []
    component_ids = []
    for index, component in enumerate(components):
        if isinstance(component, str):
            component_ids.append(component)
        elif isinstance(component, dict):
            component_ids.append(
                component.get("label") or component.get("id") or f"component_{index + 1}"
            )

    strokes = document["strokes"]
    links = [stroke.get("component_id") or stroke.get("component") for stroke in strokes]
    explicit_links = bool(component_ids) and all(link in component_ids for link in links)
    placements: list[dict[str, Any] | None] = [None] * len(strokes)
    unresolved: list[str] = []
    role_resolved_count = 0

    if explicit_links and relation in ("left_right", "left-right", "左右"):
        grouped = {str(component_id): [] for component_id in component_ids}
        for index, link in enumerate(links):
            grouped[str(link)].append(index)
        missing_components = [item for item in component_ids if not grouped[str(item)]]
        if missing_components:
            unresolved.extend(f"component_without_strokes:{item}" for item in missing_components)

        count = len(component_ids)
        for component_index, component_id in enumerate(component_ids):
            indices = grouped[str(component_id)]
            component_center = (component_index + 0.5) / count
            for stroke_index in indices:
                stroke = strokes[stroke_index]
                tokens = _role_tokens(stroke.get("role")) | _role_tokens(
                    stroke.get("semantic_label")
                )
                horizontal = _local_axis(tokens, "horizontal")
                vertical = _local_axis(tokens, "vertical")
                if horizontal is None and vertical is None:
                    placements[stroke_index] = {
                        "x": component_center, "y": 0.50, "scale": 0.34,
                        "basis": "explicit_component_order_only",
                        "component_id": component_id,
                        "local_role": {"horizontal": "unspecified", "vertical": "unspecified"},
                        "confidence": "moderate",
                    }
                    continue
                role_resolved_count += 1
                local_x = _HORIZONTAL_POSITION.get(horizontal, 0.50)
                local_y = _VERTICAL_POSITION.get(vertical, 0.50)
                x = component_center + (local_x - 0.50) * (0.30 / count)
                placements[stroke_index] = {
                    "x": x,
                    "y": local_y,
                    "scale": 0.34,
                    "basis": "component_order_plus_topological_stroke_role",
                    "component_id": component_id,
                    "local_role": {
                        "horizontal": horizontal or "unspecified",
                        "vertical": vertical or "unspecified",
                    },
                    "confidence": "moderate",
                }
    else:
        for index, stroke in enumerate(strokes):
            tokens = _role_tokens(stroke.get("role")) | _role_tokens(
                stroke.get("semantic_label")
            )
            horizontal = _local_axis(tokens, "horizontal")
            vertical = _local_axis(tokens, "vertical")
            if horizontal is None and vertical is None:
                unresolved.append(f"stroke_{index + 1}_topological_role")
                continue
            role_resolved_count += 1
            placements[index] = {
                "x": _HORIZONTAL_POSITION.get(horizontal, 0.50),
                "y": _VERTICAL_POSITION.get(vertical, 0.50),
                "scale": 0.30,
                "basis": "semantic_topological_role_only",
                "local_role": {
                    "horizontal": horizontal or "unspecified",
                    "vertical": vertical or "unspecified",
                },
                "confidence": "low",
            }

    for index, placement in enumerate(placements):
        if placement is None:
            unresolved.append(f"stroke_{index + 1}_placement")
            placements[index] = {
                "x": 0.50, "y": 0.50, "scale": 0.24,
                "basis": "unresolved_center_fallback", "confidence": "very_low",
            }

    levels = {item["confidence"] for item in placements if item}
    if explicit_links and not unresolved:
        status = "relational_layout_from_explicit_component_links"
    elif not explicit_links and not unresolved and "very_low" not in levels:
        status = "provisional_layout_from_semantic_role_regions"
    else:
        status = "partial_layout_with_explicit_uncertainty"
    layout_detail = (
        "component_and_topological_role_layout"
        if explicit_links and role_resolved_count == len(strokes)
        else "component_order_with_partial_role_evidence"
        if explicit_links
        else "semantic_role_regions_only"
    )

    return {
        "layout_version": "semantic-relational-layout-0.2",
        "character": character,
        "style": style,
        "structural_relation": relation,
        "placements": placements,
        "layout_status": status,
        "layout_detail": layout_detail,
        "role_resolved_count": role_resolved_count,
        "unresolved_requirements": unresolved,
        "geometry_used": False,
        "reference_geometry_used": False,
        "author_coordinates_required": False,
        "source_policy": "reviewed_component_order_and_traditional_topological_role_semantics",
        "limitations": [
            "normalized positions are qualitative execution parameters, not measured calligraphy geometry",
            "role categories do not uniquely determine stroke curvature, pressure, or exact placement",
            "expert validation is required before describing output as faithful calligraphy",
        ],
    }
