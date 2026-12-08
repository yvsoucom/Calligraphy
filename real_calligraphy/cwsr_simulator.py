"""Legacy geometry-driven CWSR brush simulation and vector ink rendering.

Copyright (c) 2024-2026 Lican Huang and Rui Huang
SPDX-License-Identifier: MIT
Conception: Rui Huang
Software design and implementation: Lican Huang

This module remains available for legacy grid documents and optional direct
trajectory inputs. Trajectories are NOT required by the primary semantic
notation API in real_calligraphy.semantic. New knowledge-authoring workflows
should create semantic records and compile expert-informed execution plans.
A future semantic rendering backend will infer geometry internally.

This is a procedural research renderer. Numerical style profiles are explicit
implementation hypotheses, not measured expert constants or validated models
of historical calligraphy.
"""
from __future__ import annotations

import math
from typing import Dict, Iterable, List, Sequence, Tuple
from xml.etree.ElementTree import Element, SubElement, ElementTree

from .stroke_types import normalize_stroke_type

Point = Tuple[float, float]

STYLE_PROFILES: Dict[str, dict] = {
    "kaishu": {"width": 23.0, "pressure": (0.78, 1.22, 0.62), "taper": 0.34,
               "curvature": 0.035, "nib_angle": -0.18, "speed": 0.72,
               "corner": "controlled", "horizontal_wave": 0.00, "dryness": 0.025,
               "description": "controlled discrete strokes, clear starts, turns and finishes"},
    "xingshu": {"width": 20.0, "pressure": (0.68, 1.12, 0.42), "taper": 0.55,
                "curvature": 0.075, "nib_angle": -0.32, "speed": 1.08,
                "corner": "flowing", "horizontal_wave": 0.025, "dryness": 0.045,
                "description": "accelerated trajectories, tapered exits and optional flying connections"},
    "caoshu": {"width": 18.0, "pressure": (0.56, 1.28, 0.24), "taper": 0.78,
               "curvature": 0.13, "nib_angle": -0.48, "speed": 1.42,
               "corner": "continuous", "horizontal_wave": 0.035, "dryness": 0.075,
               "description": "highly dynamic pressure, continuous movement and expressive taper"},
    "lishu": {"width": 25.0, "pressure": (0.78, 1.16, 0.72), "taper": 0.28,
              "curvature": 0.018, "nib_angle": 0.10, "speed": 0.66,
              "corner": "angular", "horizontal_wave": 0.095, "dryness": 0.018,
              "description": "stable structure, horizontal wave and silkworm-head/flying-goose hypotheses"},
    "zhuanshu": {"width": 17.0, "pressure": (0.91, 1.00, 0.91), "taper": 0.10,
                 "curvature": 0.16, "nib_angle": 0.0, "speed": 0.58,
                 "corner": "rounded", "horizontal_wave": 0.0, "dryness": 0.008,
                 "description": "uniform line weight and rounded continuous turns"},
}


def _xy(point: Sequence[float], size: int, margin: float) -> Point:
    row, col = float(point[0]), float(point[1])
    usable = size - 2 * margin
    return margin + (col - 1) * usable / 8.0, margin + (row - 1) * usable / 8.0


def _raw_points(stroke: dict, size: int, margin: float) -> List[Point]:
    # Knowledge-first documents may provide a direct trajectory. This path is
    # independent of the legacy 1..9 row/column notation and needs no grid.
    trajectory = stroke.get("trajectory") or stroke.get("path_points")
    if trajectory is not None:
        if not isinstance(trajectory, (list, tuple)) or len(trajectory) < 2:
            raise ValueError("trajectory must contain at least two points")
        coordinate_space = stroke.get("coordinate_space", "normalized")
        points: List[Point] = []
        for point in trajectory:
            if not isinstance(point, (list, tuple)) or len(point) != 2:
                raise ValueError("trajectory points must be (x, y) pairs")
            x, y = float(point[0]), float(point[1])
            if not (math.isfinite(x) and math.isfinite(y)):
                raise ValueError("trajectory coordinates must be finite")
            if coordinate_space == "normalized":
                if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
                    raise ValueError("normalized trajectory coordinates must be between 0 and 1")
                usable = size - 2 * margin
                x, y = margin + x * usable, margin + y * usable
            elif coordinate_space != "canvas":
                raise ValueError("coordinate_space must be 'normalized' or 'canvas'")
            points.append((x, y))
        return points

    segments = stroke.get("segments") or []
    if segments:
        pts = [_xy(segments[0]["start"], size, margin)]
        for seg in segments:
            p = _xy(seg["end"], size, margin)
            if math.dist(pts[-1], p) > 0.5:
                pts.append(p)
    else:
        a, b = _xy(stroke["start"], size, margin), _xy(stroke["end"], size, margin)
        if math.dist(a, b) < 1.0:
            # A point stroke has a short directional trajectory inferred from its
            # semantic type; the direction remains explicitly recorded as inferred.
            raw_kind = stroke.get("stroke_type", stroke.get("type", "dian"))
            try:
                kind = normalize_stroke_type(raw_kind)
            except (KeyError, ValueError):
                kind = str(raw_kind).lower()
            vectors = {"dian": (0.34, 0.88), "longdian": (0.56, 0.72)}
            dx, dy = vectors.get(kind, (0.18, 0.82))
            a, b = (a[0] - dx * 12, a[1] - dy * 12), (b[0] + dx * 12, b[1] + dy * 12)
        pts = [a, b]
    return pts


def _catmull_rom(points: Sequence[Point], steps: int, tension: float) -> List[Point]:
    if len(points) < 2:
        return list(points)
    out: List[Point] = []
    extended = [points[0], *points, points[-1]]
    for i in range(1, len(extended) - 2):
        p0, p1, p2, p3 = extended[i - 1:i + 3]
        for j in range(steps):
            t = j / float(steps)
            t2, t3 = t*t, t*t*t
            # Cardinal/Catmull-Rom spline; tension controls tangent magnitude.
            m1x, m1y = (p2[0]-p0[0])*tension, (p2[1]-p0[1])*tension
            m2x, m2y = (p3[0]-p1[0])*tension, (p3[1]-p1[1])*tension
            h00, h10, h01, h11 = 2*t3-3*t2+1, t3-2*t2+t, -2*t3+3*t2, t3-t2
            out.append((h00*p1[0]+h10*m1x+h01*p2[0]+h11*m2x,
                        h00*p1[1]+h10*m1y+h01*p2[1]+h11*m2y))
    out.append(points[-1])
    return out


def simulate_stroke(stroke: dict, style: str, size: int = 1024,
                    margin: float | None = None) -> List[dict]:
    """Return sampled centerline, pressure, nib angle and width for one stroke."""
    if style not in STYLE_PROFILES:
        raise ValueError(f"Unknown CWSR style: {style}")
    profile = STYLE_PROFILES[style]
    margin = margin if margin is not None else size * 0.16
    raw = _raw_points(stroke, size, margin)
    tension = {"kaishu": 0.18, "xingshu": 0.30, "caoshu": 0.38,
               "lishu": 0.14, "zhuanshu": 0.42}[style]
    center = _catmull_rom(raw, 12, tension)
    if len(center) < 2:
        return []
    total = max(1e-6, sum(math.dist(center[i-1], center[i]) for i in range(1, len(center))))
    p0, pm, p1 = profile["pressure"]
    samples, travelled = [], 0.0
    raw_kind = stroke.get("stroke_type", stroke.get("type", ""))
    try:
        kind = normalize_stroke_type(raw_kind)
    except (KeyError, ValueError):
        kind = str(raw_kind).lower()
    for i, point in enumerate(center):
        if i:
            travelled += math.dist(center[i-1], point)
        t = travelled / total
        # Smooth pressure envelope with independent entry/body/exit phases.
        if t < 0.28:
            u = t / 0.28
            pressure = p0 + (pm-p0) * (u*u*(3-2*u))
        else:
            u = (t-0.28)/0.72
            pressure = pm + (p1-pm) * (u*u*(3-2*u))
        # Style-specific horizontal wave: a subtle rise/fall, strongest in Lishu.
        x, y = point
        if style == "lishu" and ("heng" in kind or "horizontal" in kind):
            y += math.sin(math.pi*t) * profile["horizontal_wave"] * size
        # Stroke-level overrides permit notation to carry measured performance data.
        perf = stroke.get("performance", {})
        pressure *= float(perf.get("pressure_scale", 1.0))
        width_scale = float(perf.get("width_scale", 1.0))
        taper = profile["taper"]
        envelope = max(0.22, 1.0 - taper * (t**2 if t > 0.72 else 0.0))
        width = profile["width"] * width_scale * pressure * envelope
        if style == "lishu" and ("heng" in kind or "horizontal" in kind):
            # Clerical horizontal strokes carry a fuller body and a controlled
            # terminal wave; this is a rendering hypothesis, not a universal rule.
            width *= 1.0 + 0.16 * math.sin(math.pi * t)
        # Local tangent plus style-specific brush/nib orientation.
        prev = center[max(0, i-1)]
        nxt = center[min(len(center)-1, i+1)]
        angle = math.atan2(nxt[1]-prev[1], nxt[0]-prev[0]) + profile["nib_angle"]
        samples.append({"x": x, "y": y, "pressure": pressure, "width": width,
                        "angle": angle, "t": t, "wetness": max(0.2, 0.92-profile["dryness"]*t),
                        "speed": profile["speed"], "style": style})
    return samples


def _outline(samples: Sequence[dict], style: str) -> List[Point]:
    profile = STYLE_PROFILES[style]
    left, right = [], []
    for i, s in enumerate(samples):
        a = samples[max(0, i-1)]; b = samples[min(len(samples)-1, i+1)]
        dx, dy = b["x"]-a["x"], b["y"]-a["y"]
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy/length, dx/length
        # Flat/elliptical brush nib response varies by script family.
        anisotropy = 1.30 if style == "lishu" else 0.92 if style == "zhuanshu" else 1.08
        normal_angle = math.atan2(ny, nx)
        nib_delta = normal_angle - s["angle"]
        nib_projection = math.sqrt((anisotropy * math.cos(nib_delta))**2 +
                                   ((1.0 / anisotropy) * math.sin(nib_delta))**2)
        half = s["width"] * 0.5 * nib_projection
        left.append((s["x"]+nx*half, s["y"]+ny*half))
        right.append((s["x"]-nx*half, s["y"]-ny*half))
    return left + list(reversed(right))


def _path(points: Sequence[Point]) -> str:
    if not points:
        return ""
    return "M " + " L ".join(f"{x:.2f},{y:.2f}" for x, y in points) + " Z"


def render_document(document: dict, output_path: str | None = None,
                    size: int = 1024) -> Element:
    """Render a CWSR notation document as filled variable-width brush outlines."""
    style = document["style"]
    if style not in STYLE_PROFILES:
        raise ValueError(f"No simulator profile for {style}")
    svg = Element("svg", {"xmlns": "http://www.w3.org/2000/svg", "width": str(size),
                          "height": str(size), "viewBox": f"0 0 {size} {size}"})
    SubElement(svg, "title").text = f"CWSR {style}: {document['character']}"
    SubElement(svg, "desc").text = (
        "Procedural brush simulation from CWSR stroke notation. "
        "Experimental style hypothesis; reference validation required.")
    SubElement(svg, "rect", {"x":"0", "y":"0", "width":str(size), "height":str(size),
                              "fill":"#fffdf8"})
    layer = SubElement(svg, "g", {"fill":"#171512", "stroke":"none"})
    for stroke in document["payload"]["strokes"]:
        samples = simulate_stroke(stroke, style, size)
        if not samples:
            continue
        shape = _outline(samples, style)
        SubElement(layer, "path", {"d":_path(shape), "fill":"#171512", "opacity":"0.96"})
        # Ink pooling at deliberate pauses can be expressed in performance metadata.
        if stroke.get("performance", {}).get("pause_at_end"):
            end = samples[-1]
            SubElement(layer, "ellipse", {"cx":f"{end['x']:.2f}", "cy":f"{end['y']:.2f}",
                "rx":f"{end['width']*0.62:.2f}", "ry":f"{end['width']*0.48:.2f}",
                "fill":"#171512", "opacity":"0.18"})
    # Running/cursive links are drawn only when explicitly encoded in notation;
    # the renderer never invents connections from proximity alone.
    if style in ("xingshu", "caoshu"):
        strokes = document["payload"]["strokes"]
        for index, stroke in enumerate(strokes[:-1]):
            if not stroke.get("connect_to_next", False):
                continue
            a = simulate_stroke(stroke, style, size)[-1]
            b = simulate_stroke(strokes[index+1], style, size)[0]
            dx, dy = b["x"]-a["x"], b["y"]-a["y"]
            dist = math.hypot(dx, dy)
            if dist > size * 0.18:
                continue
            cx, cy = (a["x"]+b["x"])/2, (a["y"]+b["y"])/2 - min(18.0, dist*0.12)
            d = f"M {a['x']:.2f},{a['y']:.2f} Q {cx:.2f},{cy:.2f} {b['x']:.2f},{b['y']:.2f}"
            SubElement(layer, "path", {"d":d, "fill":"none", "stroke":"#171512",
                "stroke-width":f"{max(1.2, min(a['width'], b['width'])*0.16):.2f}",
                "stroke-linecap":"round", "opacity":"0.52"})
    if output_path:
        ElementTree(svg).write(output_path, encoding="utf-8", xml_declaration=True)
    return svg


def save_svg(document: dict, output_path: str, size: int = 1024) -> str:
    render_document(document, output_path, size)
    return output_path
