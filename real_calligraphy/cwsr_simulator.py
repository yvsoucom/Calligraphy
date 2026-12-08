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
