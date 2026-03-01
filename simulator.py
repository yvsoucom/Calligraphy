import svgwrite
import numpy as np
import random
from math import hypot

# ---------- helpers ----------

def lerp(a, b, t):
    return a + (b - a) * t

def distance(p1, p2):
    return hypot(p2[0] - p1[0], p2[1] - p1[1])

# ---------- stroke simulator ----------

def simulate_stroke(
    points,
    pressures=None,
    base_radius=6,
    ink_decay=0.003,
    jitter=0.6,
):
    """
    points: [(x, y), ...]
    pressures: [0..1] per point (optional)
    """
    if pressures is None:
        pressures = [1.0] * len(points)

    ink = 1.0
    samples = []

    for i in range(len(points) - 1):
        p0 = points[i]
        p1 = points[i + 1]
        pressure = pressures[i]

        seg_len = distance(p0, p1)
        steps = max(int(seg_len / 2), 1)

        for s in range(steps):
            t = s / steps
            x = lerp(p0[0], p1[0], t)
            y = lerp(p0[1], p1[1], t)

            # jitter (hand instability)
            x += random.uniform(-jitter, jitter)
            y += random.uniform(-jitter, jitter)

            speed = seg_len / steps
            radius = base_radius * pressure / (1 + speed * 0.1)

            opacity = max(0.05, ink)

            samples.append((x, y, radius, opacity))

            ink -= ink_decay

    return samples

# ---------- SVG renderer ----------

def render_svg(samples, filename="calligraphy.svg", size=(500, 500)):
    dwg = svgwrite.Drawing(filename, size=size)
    dwg.add(dwg.rect(insert=(0, 0), size=size, fill="white"))

    for x, y, r, a in samples:
        dwg.add(
            dwg.circle(
                center=(x, y),
                r=r,
                fill="black",
                opacity=a,
            )
        )

    dwg.save()

# ---------- demo stroke ----------

if __name__ == "__main__":
    # Example: a diagonal brush stroke (like 永的撇)
    stroke_points = [
        (100, 80),
        (120, 120),
        (150, 180),
        (200, 260),
        (260, 340),
    ]

    pressures = [0.9, 1.0, 0.8, 0.6, 0.4]

    samples = simulate_stroke(
        stroke_points,
        pressures,
        base_radius=10,
        ink_decay=0.002,
    )

    render_svg(samples, "calligraphy_stroke.svg")