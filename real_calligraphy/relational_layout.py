"""Procedural relational layout from semantic stroke roles and reviewed structure.

This module generates provisional normalized placement parameters. It never reads
reference glyph geometry, raster images, SVG paths, or author-entered coordinates.
Positions are estimates derived from explicit component links and semantic role
language; missing evidence is represented in the returned confidence/status.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any

_VERTICAL_ORDER = ("upper", "middle", "lower")
_HORIZONTAL_ORDER = ("left", "center", "right")


def _axis_category(tokens: set[str], axis: str) -> str | None:
    if axis == "vertical":
        if tokens & {"upper", "top", "head"}:
            return "upper"
        if tokens & {"middle", "center", "central"}:
            return "middle"
        if tokens & {"lower", "bottom", "foot"}:
            return "lower"
    else:
        if "left" in tokens:
            return "left"
        if "right" in tokens:
            return "right"
        if tokens & {"middle", "center", "central"}:
            return "center"
    return None


def _role_tokens(role: Any) -> set[str]:
    text = str(role or "").lower().replace("-", "_").replace(" ", "_")
    tokens = set(text.split("_"))
    aliases = {
        "上": "upper", "下": "lower", "左": "left", "右": "right",
        "中": "middle", "内": "internal", "外": "outer",
    }
    tokens.update(aliases[token] for token in list(tokens) if token in aliases)
    return tokens


def compile_procedural_layout(document: dict[str, Any]) -> dict[str, Any]:
    """Create per-stroke relative placement hints from semantic annotations."""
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
            component_ids.append(component.get("label") or component.get("id") or f"component_{index + 1}")

    strokes = document["strokes"]
    explicit_component_links = [
        stroke.get("component_id") or stroke.get("component")
        for stroke in strokes
    ]
    has_component_links = bool(component_ids) and all(
        link in component_ids for link in explicit_component_links
    )
    grouped: dict[str, list[int]] = defaultdict(list)
    placements: list[dict[str, Any] | None] = [None] * len(strokes)
    unresolved: list[str] = []

    # Explicit stroke-to-component links take precedence over role heuristics.
    if has_component_links and relation in ("left_right", "left-right", "左右"):
        for index, link in enumerate(explicit_component_links):
            grouped[str(link)].append(index)
        for component_index, component_id in enumerate(component_ids):
            center_x = (component_index + 0.5) / len(component_ids)
            indices = grouped[str(component_id)]
            for local_index, stroke_index in enumerate(indices):
                offset = (local_index - (len(indices) - 1) / 2) * 0.035
                placements[stroke_index] = {
                    "x": center_x, "y": 0.50 + offset, "scale": min(0.46, 0.72 / max(1, len(component_ids))),
                    "basis": "explicit_stroke_component_link_and_left_right_relation",
                    "confidence": "moderate",
                }
    else:
        # Spatial words in reviewed semantic roles provide coarse structural
        # regions. They do not specify a stroke trajectory or exact position.
        token_sets = [
            _role_tokens(stroke.get("role")) | _role_tokens(stroke.get("semantic_label"))
            for stroke in strokes
        ]
        vertical_categories = {
            category for tokens in token_sets
            if (category := _axis_category(tokens, "vertical")) is not None
        }
        horizontal_categories = {
            category for tokens in token_sets
            if (category := _axis_category(tokens, "horizontal")) is not None
        }

        def relative_positions(categories: set[str], order: tuple[str, ...]) -> dict[str, float]:
            active = [category for category in order if category in categories]
            if len(active) <= 1:
                return {category: 0.50 for category in active}
            return {
                category: (rank + 1) / (len(active) + 1)
                for rank, category in enumerate(active)
            }

        vertical_positions = relative_positions(vertical_categories, _VERTICAL_ORDER)
        horizontal_positions = relative_positions(horizontal_categories, _HORIZONTAL_ORDER)

        for index, stroke in enumerate(strokes):
            tokens = token_sets[index]
            vertical = _axis_category(tokens, "vertical")
            horizontal = _axis_category(tokens, "horizontal")
            if vertical is not None or horizontal is not None:
                placements[index] = {
                    "x": horizontal_positions.get(horizontal, 0.50),
                    "y": vertical_positions.get(vertical, 0.50),
                    "scale": 0.43,
                    "basis": "semantic_stroke_role_region_hint",
                    "confidence": "low_to_moderate",
                }
            elif relation in ("single_block", "complex_single_block", "独体"):
                placements[index] = {
                    "x": 0.50, "y": 0.50, "scale": 0.40,
                    "basis": "single_block_centered_uncertain_fallback",
                    "confidence": "low",
                }
            else:
                unresolved.append(f"stroke_{index + 1}_spatial_role")

    # Distribute strokes sharing a broad role region without imposing a grid.
    # The offset is a small local separation, not a canonical character template.
    by_region: dict[tuple[float, float], list[int]] = defaultdict(list)
    for index, item in enumerate(placements):
        if item is not None:
            by_region[(item["x"], item["y"])].append(index)
    for indices in by_region.values():
        if len(indices) < 2:
            continue
        for rank, stroke_index in enumerate(indices):
            item = placements[stroke_index]
            centered = rank - (len(indices) - 1) / 2
            local_spacing = 0.06 / (len(indices) + 1)
            item["x"] += centered * local_spacing
            item["y"] += centered * local_spacing * 0.7

    for index, item in enumerate(placements):
        if item is None:
            unresolved.append(f"stroke_{index + 1}_placement")
            item = {
                "x": 0.50, "y": 0.50, "scale": 0.34,
                "basis": "unresolved_center_fallback",
                "confidence": "very_low",
            }
            placements[index] = item

    confidence_levels = {item["confidence"] for item in placements if item}
    if confidence_levels == {"moderate"}:
        status = "relational_layout_from_explicit_component_links"
    elif not unresolved and "very_low" not in confidence_levels:
        status = "provisional_layout_from_semantic_role_regions"
    else:
        status = "partial_layout_with_explicit_uncertainty"

    return {
        "layout_version": "semantic-relational-layout-0.1",
        "character": character,
        "style": style,
        "structural_relation": relation,
        "placements": placements,
        "layout_status": status,
        "unresolved_requirements": unresolved,
        "geometry_used": False,
        "reference_geometry_used": False,
        "author_coordinates_required": False,
        "source_policy": "reviewed_structure_and_semantic_role_hints_only",
        "limitations": [
            "role-derived regions are approximate and are not expert-validated character coordinates",
            "stroke order and role labels do not determine a unique glyph layout",
            "component-level placement requires explicit reviewed stroke-to-component links",
        ],
    }
