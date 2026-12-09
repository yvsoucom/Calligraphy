# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

from layer3_implementation.real_calligraphy.stroke_registry import StrokeRegistry
from layer3_implementation.real_calligraphy.stroke_engine import StrokeEngine
from layer3_implementation.real_calligraphy.stroke_plugins import register_default_strokes


class StrokeRenderSystem:

    def __init__(self):
        self.registry = StrokeRegistry()
        self.engine = StrokeEngine()

        # 👇 registration moved OUTSIDE system
        register_default_strokes(self.registry, self.engine)

    def render_stroke(self, svg_group, stroke, connections, size, **kwargs):

        stroke_type = stroke.type
        print (f"Rendering stroke of type: {stroke_type}")
        fn = self.registry.get(stroke_type)
        print (f"Retrieved rendering function: {fn}")

        if fn is None:
            print(f"⚠ Unknown stroke type: {stroke_type}")
            return

        return fn(svg_group, stroke, connections, size, **kwargs) 