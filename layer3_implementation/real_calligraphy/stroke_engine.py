# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

from layer3_implementation.real_calligraphy.draw_stroke import draw_stroke

class StrokeEngine:
    def __init__(self):
        self.engine = draw_stroke()

    def draw(self, fn, svg_group, stroke, connections, size, **kwargs):
        return fn(svg_group, stroke, connections, size, **kwargs)
