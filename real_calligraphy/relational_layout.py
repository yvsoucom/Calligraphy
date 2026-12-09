"""Relational layout compiler for semantic calligraphy strokes.

Component patterns describe topological relations (enclosure, hook, crossing),
not copied glyph contours. The renderer derives fresh normalized paths from
these semantic constraints. No reference geometry or authored per-character
stroke coordinates are consumed.
"""
from __future__ import annotations

from typing import Any


def _component_bounds(index: int, count: int) -> tuple[float, float, float, float]:
    """Derive broad component regions from their ordered relation."""
    gap = 0.08
    usable = 0.84
    width = (usable - gap * (count - 1)) / count
    left = 0.08 + index * (width + gap)
    return left, 0.16, left + width, 0.84


def _map_local_path(
    commands: list[tuple[str, tuple[float, ...]]],
    bounds: tuple[float, float, float, float],
) -> list[tuple[str, tuple[float, ...]]]:
    x0, y0, x1, y1 = bounds
    return [
        (command, tuple(
            x0 + values[i] * (x1 - x0) if i % 2 == 0
            else y0 + values[i] * (y1 - y0)
            for i in range(len(values))
        ))
        for command, values in commands
    ]


def _pattern_path(
    pattern: str,
    role: str,
    bounds: tuple[float, float, float, float],
) -> tuple[list[tuple[str, tuple[float, ...]]], tuple[bool, bool]] | None:
    """Generate a centerline and endpoint-join semantics from topology roles."""
    if pattern == "rectangular_enclosure":
        rules = {
            "left_boundary": (
                [("M", (0.14, 0.02)), ("L", (0.14, 0.98))], (True, True)
            ),
            "upper_right_turn": (
                [("M", (0.14, 0.02)), ("L", (0.88, 0.02)), ("L", (0.88, 0.98))],
                (True, True),
            ),
            "inner_horizontal_middle": (
                [("M", (0.14, 0.50)), ("L", (0.88, 0.50))], (True, True)
            ),
            "lower_closing_horizontal": (
                [("M", (0.14, 0.98)), ("L", (0.88, 0.98))], (True, True)
            ),
        }
    elif pattern == "double_door_enclosure":
        rules = {
            "left_leaf_outer_vertical": (
                [("M", (0.12, 0.06)), ("L", (0.12, 0.94))], (False, False)
            ),
            "left_leaf_upper_turn": (
                [("M", (0.12, 0.06)), ("L", (0.46, 0.06)), ("L", (0.46, 0.94))],
                (True, False),
            ),
            "left_leaf_inner_upper": (
                [("M", (0.12, 0.38)), ("L", (0.46, 0.38))], (False, False)
            ),
            "left_leaf_inner_lower_primary_wave": (
                [("M", (0.12, 0.66)), ("L", (0.46, 0.66))], (False, False)
            ),
            "right_leaf_inner_vertical": (
                [("M", (0.56, 0.18)), ("L", (0.56, 0.86))], (False, False)
            ),
            "right_leaf_upper_horizontal": (
                [("M", (0.56, 0.06)), ("L", (0.90, 0.06))], (False, True)
            ),
            "right_leaf_inner_horizontal": (
                [("M", (0.56, 0.38)), ("L", (0.90, 0.38))], (False, False)
            ),
            "right_leaf_outer_hooked_boundary": (
                [("M", (0.90, 0.06)), ("L", (0.90, 0.88)),
                 ("Q", (0.90, 0.98, 0.78, 0.94))], (True, False)
            ),
        }
    elif pattern == "slant_hooked_enclosure":
        rules = {
            "left_falling_boundary": (
                [("M", (0.35, 0.02)), ("Q", (0.28, 0.48, 0.12, 0.98))],
                (True, False),
            ),
            "upper_right_hook": (
                [("M", (0.35, 0.02)), ("L", (0.90, 0.02)),
                 ("L", (0.90, 0.92)), ("Q", (0.88, 1.02, 0.68, 0.96))],
                (True, False),
            ),
            "inner_horizontal_upper": (
                [("M", (0.273832, 0.42)), ("L", (0.90, 0.42))], (True, True)
            ),
            "inner_horizontal_lower": (
                [("M", (0.208883, 0.68)), ("L", (0.90, 0.68))], (True, True)
            ),
        }
    else:
        return None
    result = rules.get(role)
    if result is None:
        return None
    commands, endpoint_connections = result
    return _map_local_path(commands, bounds), endpoint_connections


def compile_procedural_layout(document: dict[str, Any]) -> dict[str, Any]:
    """Compile explicit component relationships into generated path constraints."""
    character = document["character"]
    style = document["style"]
    structure = document.get("structure") or {}
    relation = structure.get("structure_type") or structure.get("type") or "unresolved"
    components = structure.get("components") or []
    component_ids = []
    component_patterns: dict[str, str] = {}
    for index, component in enumerate(components):
        if isinstance(component, str):
            component_id = component
            pattern = ""
        elif isinstance(component, dict):
            component_id = component.get("label") or component.get("id") or f"component_{index + 1}"
            pattern = component.get("layout_pattern", "")
        else:
            continue
        component_ids.append(component_id)
        component_patterns[str(component_id)] = pattern

    strokes = document["strokes"]
    links = [stroke.get("component_id") or stroke.get("component") for stroke in strokes]
    explicit_links = bool(component_ids) and all(link in component_ids for link in links)
    placements: list[dict[str, Any]] = []
    unresolved: list[str] = []
    pattern_count = 0

    for index, stroke in enumerate(strokes):
        component_id = links[index]
        component_index = component_ids.index(component_id) if explicit_links else 0
        pattern = component_patterns.get(str(component_id), "")
        bounds = _component_bounds(component_index, len(component_ids)) if explicit_links else (0.08, 0.16, 0.92, 0.84)
        role = str(stroke.get("role") or "")
        generated = _pattern_path(pattern, role, bounds)
        component_center = (
            (component_index + 0.5) / len(component_ids)
            if explicit_links and component_ids else 0.50
        )
        if generated:
            path, endpoint_connections = generated
            pattern_count += 1
            placements.append({
                "x": component_center,
                "y": 0.50,
                "component_id": component_id,
                "component_pattern": pattern,
                "structural_role": role,
                "path_commands": path,
                "endpoint_connections": endpoint_connections,
                "basis": "component_topology_and_stroke_role",
                "confidence": "provisional",
            })
        else:
            if explicit_links:
                placements.append({
                    "x": component_center,
                    "y": 0.50,
                    "component_id": component_id,
                    "component_pattern": pattern,
                    "structural_role": role,
                    "path_commands": None,
                    "endpoint_connections": (False, False),
                    "basis": "explicit_component_order_without_topology_pattern",
                    "confidence": "moderate",
                })
            else:
                tokens = set(role.lower().replace("-", "_").split("_"))
                horizontal = (
                    0.22 if tokens & {"left", "upper_left"}
                    else 0.78 if tokens & {"right", "upper_right"}
                    else 0.50
                )
                vertical = (
                    0.24 if tokens & {"upper", "top", "head"}
                    else 0.76 if tokens & {"lower", "bottom", "foot"}
                    else 0.50
                )
                has_region = bool(tokens & {
                    "left", "right", "upper", "lower", "top", "bottom",
                    "head", "foot", "middle", "center",
                })
                if has_region:
                    placements.append({
                        "x": horizontal,
                        "y": vertical,
                        "component_id": component_id,
                        "component_pattern": pattern,
                        "structural_role": role,
                        "path_commands": None,
                        "endpoint_connections": (False, False),
                        "basis": "semantic_role_region_only",
                        "confidence": "low",
                    })
                else:
                    unresolved.append(f"stroke_{index + 1}_placement")
                    placements.append({
                        "x": 0.50, "y": 0.50,
                        "component_id": component_id,
                        "component_pattern": pattern,
                        "structural_role": role,
                        "path_commands": None,
                        "endpoint_connections": (False, False),
                        "basis": "unresolved_topological_path",
                        "confidence": "very_low",
                    })

    complete = explicit_links and pattern_count == len(strokes) and not unresolved
    if complete and relation in ("left_right", "left-right", "左右"):
        status = "topology_constrained_component_layout"
    elif complete:
        status = "topology_constrained_character_layout"
    elif explicit_links and relation in ("left_right", "left-right", "左右"):
        status = "relational_layout_from_explicit_component_links"
    elif not explicit_links and not unresolved:
        status = "provisional_layout_from_semantic_role_regions"
    else:
        status = "partial_layout_with_explicit_uncertainty"
    return {
        "layout_version": "semantic-topology-layout-0.4",
        "character": character,
        "style": style,
        "structural_relation": relation,
        "placements": placements,
        "layout_status": status,
        "layout_detail": "component_topology_paths" if complete else "incomplete_topology_paths",
        "topology_resolved_count": pattern_count,
        "unresolved_requirements": unresolved,
        "geometry_used": False,
        "reference_geometry_used": False,
        "author_coordinates_required": False,
        "source_policy": "component_topology_and_traditional_stroke_role_semantics",
        "limitations": [
            "topological paths are generated from qualitative structural rules, not traced glyph geometry",
            "component proportions and brush behavior remain provisional and need expert evaluation",
            "this grammar currently covers only the explicitly declared component patterns",
        ],
    }
