"""Procedural brush SVG renderer driven by semantic stroke topology.

The renderer converts component-relative topological path constraints into
fresh SVG paths and applies qualitative brush behavior. It does not trace
reference glyph contours or use MOE animation tracks.
"""
from __future__ import annotations

import html
import math
import random
from typing import Any

from real_calligraphy.semantic import validate_semantic_document
from real_calligraphy.stroke_types import normalize_stroke_type
from real_calligraphy.relational_layout import compile_procedural_layout

_CANVAS = 512
_MARGIN = 62
_BASE_WIDTH = 15.0

_GESTURES = {
    "dian": (0.30, 0.20, 0.70, 0.78, "point"),
    "heng": (0.12, 0.48, 0.88, 0.43, "line"),
    "shu": (0.51, 0.12, 0.47, 0.88, "line"),
    "pie": (0.75, 0.14, 0.24, 0.84, "curve"),
    "na": (0.22, 0.16, 0.80, 0.82, "curve"),
    "ti": (0.22, 0.78, 0.78, 0.22, "line"),
    "zhe": (0.18, 0.28, 0.80, 0.72, "fold"),
    "gou": (0.50, 0.14, 0.52, 0.82, "hook"),
    "heng_zhe": (0.12, 0.15, 0.88, 0.85, "turn"),
    "shu_zhe": (0.48, 0.12, 0.78, 0.82, "fold"),
    "heng_gou": (0.12, 0.30, 0.78, 0.72, "hook"),
    "shu_gou": (0.48, 0.12, 0.55, 0.82, "hook"),
    "heng_zhe_gou": (0.12, 0.15, 0.88, 0.82, "turn_hook"),
    "heng_zhe_ti": (0.12, 0.22, 0.78, 0.72, "fold"),
    "heng_pie": (0.12, 0.25, 0.78, 0.80, "curve"),
    "pie_dian": (0.78, 0.15, 0.25, 0.78, "curve"),
    "pie_zhe": (0.78, 0.15, 0.25, 0.78, "fold"),
    "shu_wan_gou": (0.50, 0.12, 0.50, 0.84, "hook"),
    "xie_gou": (0.25, 0.18, 0.76, 0.80, "hook"),
    "wo_gou": (0.18, 0.62, 0.82, 0.62, "hook"),
    "heng_shu": (0.12, 0.30, 0.78, 0.82, "fold"),
}

_STYLE = {
    "kaishu": {"width": 1.00, "curve": 0.12, "spread": 0.19, "finish": "articulated"},
    "xingshu": {"width": 0.94, "curve": 0.22, "spread": 0.22, "finish": "flowing"},
    "caoshu": {"width": 0.90, "curve": 0.30, "spread": 0.26, "finish": "gestural"},
    "lishu": {"width": 1.08, "curve": 0.10, "spread": 0.18, "finish": "clerical"},
    "zhuanshu": {"width": 0.88, "curve": 0.18, "spread": 0.16, "finish": "continuous"},
}


def _to_canvas(x: float, y: float) -> tuple[float, float]:
    span = _CANVAS - 2 * _MARGIN
    return _MARGIN + x * span, _MARGIN + y * span


def _topology_path(commands: list[tuple[str, tuple[float, ...]]]) -> str:
    parts = []
    for command, values in commands:
        points = [_to_canvas(values[i], values[i + 1]) for i in range(0, len(values), 2)]
        if command == "M":
            parts.append(f"M {points[0][0]:.2f},{points[0][1]:.2f}")
        elif command == "L":
            parts.append(f"L {points[0][0]:.2f},{points[0][1]:.2f}")
        elif command == "Q":
            parts.append(
                f"Q {points[0][0]:.2f},{points[0][1]:.2f} "
                f"{points[1][0]:.2f},{points[1][1]:.2f}"
            )
    return " ".join(parts)


def _gesture_path(stroke_id: str, style: str, rng: random.Random,
                  anchor_x: float, anchor_y: float, scale_hint: float) -> str:
    x1, y1, x2, y2, kind = _GESTURES.get(stroke_id, _GESTURES["heng"])
    profile = _STYLE[style]
    scale = scale_hint * rng.uniform(0.96, 1.04)
    sx = anchor_x - (x1 + x2) * scale / 2
    sy = anchor_y - (y1 + y2) * scale / 2
    ax, ay = _to_canvas(x1 * scale + sx, y1 * scale + sy)
    bx, by = _to_canvas(x2 * scale + sx, y2 * scale + sy)
    vx, vy = bx - ax, by - ay
    length = max(1.0, math.hypot(vx, vy))
    nx, ny = -vy / length, vx / length
    bend = profile["curve"] * length * rng.uniform(-0.8, 0.8)
    if kind in ("turn", "turn_hook"):
        corner_x, corner_y = ax + vx * 0.76, ay + vy * 0.20
        if kind == "turn_hook":
            hook_x, hook_y = bx - vx * 0.16, by - vy * 0.04
            return (f"M {ax:.2f},{ay:.2f} L {corner_x:.2f},{ay:.2f} "
                    f"Q {bx:.2f},{ay:.2f} {bx:.2f},{corner_y:.2f} "
                    f"L {bx:.2f},{hook_y:.2f} Q {bx:.2f},{by:.2f} {hook_x:.2f},{by:.2f}")
        return (f"M {ax:.2f},{ay:.2f} L {corner_x:.2f},{ay:.2f} "
                f"Q {bx:.2f},{ay:.2f} {bx:.2f},{corner_y:.2f} L {bx:.2f},{by:.2f}")
    if kind == "curve":
        cx, cy = (ax + bx) / 2 + nx * bend, (ay + by) / 2 + ny * bend
        return f"M {ax:.2f},{ay:.2f} Q {cx:.2f},{cy:.2f} {bx:.2f},{by:.2f}"
    return f"M {ax:.2f},{ay:.2f} L {bx:.2f},{by:.2f}"


def render_brush_svg(document: dict[str, Any], *, seed: int = 42,
                     background: str = "#f7f2e7", ink: str = "#17130f") -> dict[str, Any]:
    validate_semantic_document(document)
    if not isinstance(seed, int):
        raise TypeError("seed must be an integer")
    for name, color in (("background", background), ("ink", ink)):
        if not isinstance(color, str) or not color.startswith("#") or len(color) not in (4, 7):
            raise ValueError(f"{name} must be a 3- or 6-digit hexadecimal color")
    style = document["style"]
    profile = _STYLE[style]
    rng = random.Random(seed)
    layout = compile_procedural_layout(document)
    paths = []
    for index, stroke in enumerate(document["strokes"]):
        stroke_id = normalize_stroke_type(stroke["stroke_type"])
        placement = layout["placements"][index]
        path_commands = placement.get("path_commands")
        if path_commands:
            path = _topology_path(path_commands)
        else:
            # Generic exploratory fallback for characters without a reviewed
            # component topology grammar. It is never presented as a resolved glyph.
            anchor_x = rng.uniform(0.25, 0.75)
            anchor_y = rng.uniform(0.25, 0.75)
            path = _gesture_path(stroke_id, style, rng, anchor_x, anchor_y, 0.30)
        role = str(stroke.get("role", "")).lower()
        principal = any(token in role for token in ("principal", "main", "主笔", "主横", "主竖"))
        width = _BASE_WIDTH * profile["width"] * (1.12 if principal else 1.0)
        width *= rng.uniform(0.94, 1.06)
        opacity = rng.uniform(0.90, 0.98)
        paths.append(
            f'<path d="{path}" fill="none" stroke="{ink}" '
            f'stroke-width="{width:.2f}" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="{opacity:.3f}"/>'
        )
    label = html.escape(document["character"])
    title = html.escape(f"{label} — {style} procedural brush study")
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_CANVAS} {_CANVAS}" '
        f'role="img" aria-label="{title}"><title>{title}</title>'
        f'<rect width="100%" height="100%" fill="{background}"/>'
        + "".join(paths) + "</svg>"
    )
    return {
        "renderer_version": "procedural-brush-svg-0.3",
        "character": document["character"],
        "style": style,
        "seed": seed,
        "format": "svg",
        "svg": svg,
        "stroke_mark_count": len(document["strokes"]),
        "layout_method": layout["layout_status"],
        "layout_plan": layout,
        "brush_model": "qualitative_style_specific_brush_profile",
        "generation_geometry_source": "procedural_topological_constraints",
        "reference_geometry_used": False,
        "author_coordinates_required": False,
        "visual_status": (
            "topology_constrained_exploratory_rendering"
            if layout["layout_status"] == "topology_constrained_component_layout"
            else "exploratory_brush_mark_study_not_character_faithful_reconstruction"
        ),
        "limitations": [
            *layout["limitations"],
            "brush footprint and pressure remain qualitative, not physically calibrated",
        ],
    }
