"""Procedural brush SVG renderer driven by semantic stroke topology.

The renderer generates a centerline from component topology, then derives a
qualitative variable-width brush footprint. It does not trace reference glyph
contours or use MOE animation tracks.
"""
from __future__ import annotations

import html
import math
import random
from typing import Any

from real_calligraphy.semantic import validate_semantic_document
from real_calligraphy.stroke_types import normalize_stroke_type
from real_calligraphy.relational_layout import compile_procedural_layout
from real_calligraphy.execution.master_profiles import get_master_style_profile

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
    "kaishu": {"width": 1.00, "curve": 0.12, "spread": 0.19, "finish": "articulated", "taper": 0.24, "turn": "square_pause", "turn_gain": 0.12, "pressure": 0.16, "ink": 0.12},
    "xingshu": {"width": 0.94, "curve": 0.22, "spread": 0.22, "finish": "flowing", "taper": 0.34, "turn": "compressed_flowing", "turn_gain": 0.20, "pressure": 0.23, "ink": 0.17},
    "caoshu": {"width": 0.90, "curve": 0.30, "spread": 0.26, "finish": "gestural", "taper": 0.42, "turn": "accelerated_hook", "turn_gain": 0.24, "pressure": 0.29, "ink": 0.22},
    "lishu": {"width": 1.08, "curve": 0.10, "spread": 0.18, "finish": "clerical", "taper": 0.18, "turn": "deliberate_corner", "turn_gain": 0.10, "pressure": 0.19, "ink": 0.13},
    "zhuanshu": {"width": 0.88, "curve": 0.18, "spread": 0.16, "finish": "continuous", "taper": 0.14, "turn": "rounded_continuous", "turn_gain": 0.08, "pressure": 0.09, "ink": 0.10},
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


def _sample_topology_path(
    commands: list[tuple[str, tuple[float, ...]]], *, curve_steps: int = 12
) -> list[tuple[float, float]]:
    """Sample semantic line/quadratic commands for brush-footprint construction."""
    points: list[tuple[float, float]] = []
    current: tuple[float, float] | None = None
    for command, values in commands:
        if command == "M":
            current = _to_canvas(values[0], values[1])
            points.append(current)
        elif command == "L":
            current = _to_canvas(values[0], values[1])
            points.append(current)
        elif command == "Q":
            if current is None:
                raise ValueError("quadratic topology command requires a preceding move")
            control = _to_canvas(values[0], values[1])
            end = _to_canvas(values[2], values[3])
            start = current
            for step in range(1, curve_steps + 1):
                t = step / curve_steps
                u = 1.0 - t
                points.append((
                    u * u * start[0] + 2 * u * t * control[0] + t * t * end[0],
                    u * u * start[1] + 2 * u * t * control[1] + t * t * end[1],
                ))
            current = end
        else:
            raise ValueError(f"unsupported topology command: {command}")
    return points


def _brush_footprint(
    points: list[tuple[float, float]], *, width: float, style: str,
    stroke_type: str, seed: int, connected_start: bool = False,
    connected_end: bool = False, profile_override: dict[str, Any] | None = None,
) -> str:
    """Build a seeded brush ribbon with qualitative pressure and turn response."""
    if len(points) < 2:
        raise ValueError("a brush path requires at least two sampled points")
    profile = profile_override or _STYLE[style]
    rng = random.Random(seed)
    phase = rng.uniform(-math.pi, math.pi)
    taper = profile["taper"]
    stroke_factor = {
        "dian": 1.18, "pie": 0.90, "na": 1.08,
        "heng_zhe_gou": 1.04, "shu_wan_gou": 1.02,
    }.get(stroke_type, 1.0)
    if stroke_type in {"heng", "heng_zhe", "heng_gou", "heng_zhe_gou", "heng_zhe_ti", "heng_shu"}:
        stroke_factor *= profile.get("horizontal_width_multiplier", 1.0)
    elif stroke_type in {"pie", "na", "heng_pie", "pie_dian", "pie_zhe", "xie_gou"}:
        stroke_factor *= profile.get("diagonal_width_multiplier", 1.0)
    left_side, right_side = [], []
    count = len(points)
    for index, (x, y) in enumerate(points):
        before, after = points[max(0, index - 1)], points[min(count - 1, index + 1)]
        dx, dy = after[0] - before[0], after[1] - before[1]
        length = max(1e-6, math.hypot(dx, dy))
        nx, ny = -dy / length, dx / length
        t = index / (count - 1)
        turn_score = 0.0
        if 0 < index < count - 1:
            incoming = (x - before[0], y - before[1])
            outgoing = (after[0] - x, after[1] - y)
            il, ol = max(1e-6, math.hypot(*incoming)), max(1e-6, math.hypot(*outgoing))
            cosine = max(-1.0, min(1.0,
                (incoming[0] * outgoing[0] + incoming[1] * outgoing[1]) / (il * ol)))
            turn_score = (1.0 - cosine) / 2.0
        envelope = 0.86 + 0.14 * math.sin(math.pi * t) ** 0.60
        if not connected_start:
            envelope *= min(1.0, 0.12 + 0.88 * t / max(taper, 1e-3))
        if not connected_end:
            envelope *= min(1.0, 0.12 + 0.88 * (1.0 - t) / max(taper, 1e-3))
        pressure_wave = 1.0 + profile["pressure"] * (
            0.45 * math.sin(math.pi * t) + 0.18 * math.sin(2 * math.pi * t + phase))
        turn_pressure = 1.0 + profile["turn_gain"] * turn_score
        texture = 1.0 + 0.025 * math.sin(2 * math.pi * t + phase)
        half_width = width * stroke_factor * envelope * pressure_wave * turn_pressure * texture / 2
        left_side.append((x + nx * half_width, y + ny * half_width))
        right_side.append((x - nx * half_width, y - ny * half_width))
    outline = left_side + list(reversed(right_side))
    return "M " + " L ".join(f"{x:.2f},{y:.2f}" for x, y in outline) + " Z"



def _turn_pool_marks(
    points: list[tuple[float, float]], *, width: float, style: str,
    profile_override: dict[str, Any] | None = None,
) -> list[dict[str, float]]:
    """Find distinct high-curvature pauses for restrained qualitative ink pooling."""
    if len(points) < 3:
        return []
    profile = profile_override or _STYLE[style]
    scores = [0.0] * len(points)
    angles = [0.0] * len(points)
    for index in range(1, len(points) - 1):
        x, y = points[index]
        before, after = points[index - 1], points[index + 1]
        incoming = (x - before[0], y - before[1])
        outgoing = (after[0] - x, after[1] - y)
        il = max(1e-6, math.hypot(*incoming))
        ol = max(1e-6, math.hypot(*outgoing))
        cosine = max(-1.0, min(1.0,
            (incoming[0] * outgoing[0] + incoming[1] * outgoing[1]) / (il * ol)))
        scores[index] = (1.0 - cosine) / 2.0
        angles[index] = math.degrees(math.atan2(incoming[1] + outgoing[1],
                                                incoming[0] + outgoing[0]))
    threshold = 0.18 if style in ("kaishu", "lishu") else 0.24
    marks: list[dict[str, float]] = []
    min_spacing = width * 1.35
    for index in range(1, len(points) - 1):
        score = scores[index]
        if score < threshold or score < scores[index - 1] or score < scores[index + 1]:
            continue
        x, y = points[index]
        if marks and math.hypot(x - marks[-1]["x"], y - marks[-1]["y"]) < min_spacing:
            if score <= marks[-1]["strength"]:
                continue
            marks.pop()
        radius = width * (0.16 + profile["turn_gain"] * 0.55) * min(1.5, score * 2.0)
        marks.append({
            "x": x, "y": y, "radius": radius,
            "angle": angles[index], "strength": score,
        })
    return marks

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
                     background: str = "#f7f2e7", ink: str = "#17130f",
                     master_profile_id: str | None = None,
                     master_profile_overrides: dict[str, float] | None = None) -> dict[str, Any]:
    validate_semantic_document(document)
    if not isinstance(seed, int):
        raise TypeError("seed must be an integer")
    for name, color in (("background", background), ("ink", ink)):
        if not isinstance(color, str) or not color.startswith("#") or len(color) not in (4, 7):
            raise ValueError(f"{name} must be a 3- or 6-digit hexadecimal color")
    style = document["style"]
    profile = dict(_STYLE[style])
    master_profile = None
    if master_profile_id is not None:
        master_profile = get_master_style_profile(
            master_profile_id, overrides=master_profile_overrides
        )
        if master_profile["script"] != style:
            raise ValueError(
                f"master profile {master_profile_id} is for {master_profile['script']}, not {style}"
            )
        profile.update(master_profile["overrides"])
    rng = random.Random(seed)
    layout = compile_procedural_layout(document)
    prepared: list[dict[str, Any]] = []
    endpoint_disks: dict[tuple[float, float], float] = {}
    for index, stroke in enumerate(document["strokes"]):
        stroke_id = normalize_stroke_type(stroke["stroke_type"])
        placement = layout["placements"][index]
        commands = placement.get("path_commands")
        if commands:
            points = _sample_topology_path(commands)
            shear = float(profile.get("rightward_shear", 0.0))
            if shear:
                points = [
                    (x + ((y / _CANVAS) - 0.5) * _CANVAS * shear, y)
                    for x, y in points
                ]
            connected = placement.get("endpoint_connections", (False, False))
            width = _BASE_WIDTH * profile["width"] * rng.uniform(0.96, 1.04)
            outline = _brush_footprint(
                points, width=width, style=style, stroke_type=stroke_id,
                seed=seed + index * 7919,
                connected_start=bool(connected[0]),
                connected_end=bool(connected[1]),
                profile_override=profile,
            )
            for point, joined in ((points[0], connected[0]), (points[-1], connected[1])):
                if joined:
                    key = (round(point[0], 2), round(point[1], 2))
                    endpoint_disks[key] = max(endpoint_disks.get(key, 0.0), width * 0.49)
            prepared.append({
                "d": outline,
                "opacity": rng.uniform(0.93, 0.99),
                "start": points[0],
                "end": points[-1],
                "turn_marks": _turn_pool_marks(points, width=width, style=style, profile_override=profile),
            })
        else:
            # Generic exploratory fallback for characters without a reviewed
            # component topology grammar. It is never presented as a resolved glyph.
            anchor_x = rng.uniform(0.25, 0.75)
            anchor_y = rng.uniform(0.25, 0.75)
            centerline = _gesture_path(stroke_id, style, rng, anchor_x, anchor_y, 0.30)
            # Preserve the prior simple SVG stroke for unsupported topology.
            prepared.append({
                "centerline": centerline,
                "width": _BASE_WIDTH * profile["width"],
                "opacity": rng.uniform(0.90, 0.98),
            })

    paths = []
    ink_defs = []
    for index, item in enumerate(prepared):
        if "d" in item:
            gradient_id = f"ink-wash-{index}"
            ink_strength = profile["ink"]
            middle = min(1.0, item["opacity"] + ink_strength * 0.12)
            edge = max(0.45, item["opacity"] - ink_strength * 0.75)
            x1, y1 = item["start"]
            x2, y2 = item["end"]
            ink_defs.append(
                f'<linearGradient id="{gradient_id}" gradientUnits="userSpaceOnUse" '
                f'x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}">'
                f'<stop offset="0" stop-color="{ink}" stop-opacity="{edge:.3f}"/>'
                f'<stop offset="42%" stop-color="{ink}" stop-opacity="{middle:.3f}"/>'
                f'<stop offset="100%" stop-color="{ink}" stop-opacity="{edge:.3f}"/>'
                f'</linearGradient>'
            )
            paths.append(f'<path d="{item["d"]}" fill="url(#{gradient_id})"/>')
            for mark_index, mark in enumerate(item["turn_marks"]):
                pool_id = f"turn-pool-{index}-{mark_index}"
                pool_opacity = min(0.34, 0.10 + mark["strength"] * profile["turn_gain"])
                ink_defs.append(
                    f'<radialGradient id="{pool_id}">'
                    f'<stop offset="0" stop-color="{ink}" stop-opacity="{pool_opacity:.3f}"/>'
                    f'<stop offset="58%" stop-color="{ink}" stop-opacity="{pool_opacity * 0.42:.3f}"/>'
                    f'<stop offset="100%" stop-color="{ink}" stop-opacity="0"/>'
                    f'</radialGradient>'
                )
                radius = mark["radius"]
                paths.append(
                    f'<ellipse cx="{mark["x"]:.2f}" cy="{mark["y"]:.2f}" '
                    f'rx="{radius * 1.45:.2f}" ry="{radius:.2f}" '
                    f'transform="rotate({mark["angle"]:.2f} {mark["x"]:.2f} {mark["y"]:.2f})" '
                    f'fill="url(#{pool_id})"/>'
                )
        else:
            paths.append(
                f'<path d="{item["centerline"]}" fill="none" stroke="{ink}" '
                f'stroke-width="{item["width"]:.2f}" stroke-linecap="round" '
                f'stroke-linejoin="round" opacity="{item["opacity"]:.3f}"/>'
            )
    # Join pads are derived only from semantic topology endpoints explicitly
    # marked as connected; they close tiny raster gaps without altering order.
    joins = "".join(
        f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius:.2f}" fill="{ink}"/>'
        for (x, y), radius in sorted(endpoint_disks.items())
    )
    label = html.escape(document["character"])
    title = html.escape(f"{label} — {style} procedural brush study")
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_CANVAS} {_CANVAS}" '
        f'role="img" aria-label="{title}"><title>{title}</title>'
        f'<rect width="100%" height="100%" fill="{background}"/>'
        + "<defs>" + "".join(ink_defs) + "</defs>"
        + joins + "".join(paths) + "</svg>"
    )
    return {
        "renderer_version": "procedural-brush-svg-0.7" if master_profile else "procedural-brush-svg-0.6",
        "character": document["character"],
        "style": style,
        "master_profile_id": master_profile_id,
        "master_profile_benchmark_id": master_profile["benchmark_id"] if master_profile else None,
        "master_profile_parameters": dict(profile) if master_profile else None,
        "seed": seed,
        "format": "svg",
        "svg": svg,
        "stroke_mark_count": len(document["strokes"]),
        "layout_method": layout["layout_status"],
        "layout_plan": layout,
        "brush_model": "qualitative_pressure_modulated_brush_with_ink_wash",
        "pressure_model": "entry_body_turn_exit_width_modulation_with_curvature_response",
        "ink_model": "path_aligned_wash_with_local_turn_pooling",
        "turn_treatment": profile["turn"],
        "generation_geometry_source": "procedural_topological_constraints",
        "reference_geometry_used": False,
        "author_coordinates_required": False,
        "visual_status": (
            "topology_constrained_exploratory_rendering"
            if layout["layout_status"] in (
                "topology_constrained_component_layout",
                "topology_constrained_character_layout",
            )
            else "exploratory_brush_mark_study_not_character_faithful_reconstruction"
        ),
        "limitations": [
            *layout["limitations"],
            "local ink pooling is a qualitative curvature-triggered visual cue, not measured ink accumulation",
            "pressure, turn response, and ink wash are qualitative visual controls, not physical measurements",
            "brush pressure, bristle spread, ink loading, and tip angle are not empirically calibrated",
            *([f"master profile {master_profile_id} is an experimental visual hypothesis, not a historical reconstruction"] if master_profile else []),
        ],
    }
