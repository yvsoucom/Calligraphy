"""Deterministic, inspectable brush-execution simulation.

This is a procedural kinematic/ink-deposition model, not a fluid or bristle FEM
solver. Profile values are tunable hypotheses and require calibration to references.
Coordinates may use any consistent Cartesian unit system.
"""
from __future__ import annotations

import math
from typing import Iterable, Sequence

STYLE_EXECUTION_PROFILES = {
    "kaishu": {"pressure": (0.78, 1.18, 0.62), "speed": 0.72, "taper": 0.34, "nib_ratio": 1.08, "wetness_decay": 0.018, "curvature_smoothing": 0.18},
    "xingshu": {"pressure": (0.68, 1.12, 0.42), "speed": 1.08, "taper": 0.55, "nib_ratio": 1.04, "wetness_decay": 0.028, "curvature_smoothing": 0.30},
    "caoshu": {"pressure": (0.56, 1.28, 0.24), "speed": 1.42, "taper": 0.78, "nib_ratio": 1.00, "wetness_decay": 0.040, "curvature_smoothing": 0.38},
    "lishu": {"pressure": (0.78, 1.16, 0.72), "speed": 0.66, "taper": 0.28, "nib_ratio": 1.30, "wetness_decay": 0.015, "curvature_smoothing": 0.14},
    "zhuanshu": {"pressure": (0.91, 1.00, 0.91), "speed": 0.58, "taper": 0.10, "nib_ratio": 0.92, "wetness_decay": 0.010, "curvature_smoothing": 0.42},
}

def _point(p):
    if not isinstance(p, (list, tuple)) or len(p) != 2:
        raise ValueError("each trajectory point must be an (x, y) pair")
    x, y = float(p[0]), float(p[1])
    if not (math.isfinite(x) and math.isfinite(y)):
        raise ValueError("trajectory coordinates must be finite")
    return x, y

def _resample(points: Sequence[tuple[float, float]], count: int):
    if len(points) < 2:
        raise ValueError("a stroke trajectory requires at least two points")
    lengths = [0.0]
    for a, b in zip(points, points[1:]):
        lengths.append(lengths[-1] + math.dist(a, b))
    total = lengths[-1]
    if total <= 1e-9:
        raise ValueError("stroke trajectory must have non-zero length")
    result = []
    for i in range(count):
        target = total * i / (count - 1)
        j = min(len(points) - 2, next((k for k in range(len(lengths)-1) if lengths[k+1] >= target), len(points)-2))
        span = lengths[j+1] - lengths[j]
        u = 0.0 if span <= 1e-12 else (target - lengths[j]) / span
        a, b = points[j], points[j+1]
        result.append((a[0] + (b[0]-a[0])*u, a[1] + (b[1]-a[1])*u))
    return result, total

def _smoothstep(t):
    return t*t*(3.0-2.0*t)

def _pressure_at(t, values):
    start, peak, end = values
    if t <= 0.5:
        return start + (peak-start) * _smoothstep(t*2.0)
    return peak + (end-peak) * _smoothstep((t-0.5)*2.0)

def simulate_stroke(points: Iterable[Sequence[float]], style: str, *, base_width: float = 12.0,
                    pressure: Sequence[float] | None = None, wetness: float = 0.85,
                    sample_count: int = 64, speed_scale: float = 1.0,
                    nib_angle: float = 0.0) -> list[dict]:
    """Simulate time-ordered centerline, pressure, footprint, orientation and ink state."""
    if style not in STYLE_EXECUTION_PROFILES:
        raise KeyError(f"Unknown CWSR style: {style}")
    if base_width <= 0 or sample_count < 2 or speed_scale <= 0:
        raise ValueError("base_width, speed_scale and sample_count must be positive (count >= 2)")
    if not 0.0 <= wetness <= 1.0:
        raise ValueError("wetness must be between 0 and 1")
    profile = STYLE_EXECUTION_PROFILES[style]
    pressure_values = tuple(float(v) for v in (pressure or profile["pressure"]))
    if len(pressure_values) != 3 or any(v <= 0 or not math.isfinite(v) for v in pressure_values):
        raise ValueError("pressure must contain three positive finite values: start, peak, end")
    raw = [_point(p) for p in points]
    centerline, distance = _resample(raw, sample_count)
    samples, ink = [], float(wetness)
    duration = distance / (profile["speed"] * speed_scale)
    for i, (x, y) in enumerate(centerline):
        t = i / (sample_count - 1)
        before = centerline[max(0, i-1)]
        after = centerline[min(sample_count-1, i+1)]
        angle = math.atan2(after[1]-before[1], after[0]-before[0]) + nib_angle
        p = _pressure_at(t, pressure_values)
        taper = max(0.18, 1.0 - profile["taper"] * max(0.0, (t-0.68)/0.32))
        width = base_width * p * taper
        major = width * profile["nib_ratio"]
        minor = width / profile["nib_ratio"]
        samples.append({
            "index": i, "t": t, "time": duration*t, "x": x, "y": y,
            "pressure": p, "speed": distance/duration, "angle": angle,
            "width": width, "footprint_major": major, "footprint_minor": minor,
            "wetness": ink, "opacity": 0.30 + 0.70*ink,
            "style": style, "model": "procedural_kinematic_ink_v1",
        })
        ink = max(0.05, ink - profile["wetness_decay"] * (distance/(sample_count-1)) / max(base_width, 1e-6))
    return samples

def progressive_frames(samples: Sequence[dict], frame_count: int = 24) -> list[list[dict]]:
    """Return cumulative stroke prefixes suitable for SVG/GIF/video rendering."""
    if frame_count < 2:
        raise ValueError("frame_count must be at least 2")
    if len(samples) < 2:
        raise ValueError("at least two simulated samples are required")
    frames = []
    for i in range(1, frame_count + 1):
        end = max(2, math.ceil(len(samples) * i / frame_count))
        frames.append(list(samples[:end]))
    return frames
