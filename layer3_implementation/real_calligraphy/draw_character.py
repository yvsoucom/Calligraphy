# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

from config import *
from xml.etree.ElementTree import SubElement

from layer3_implementation.real_calligraphy.stroke_render_system import StrokeRenderSystem
from layer3_implementation.real_calligraphy.draw_component import ComponentLayerRenderer

class draw_character:

    def __init__(self, category="kaishu", style="wangxizhi"):
        self.stroke_system = StrokeRenderSystem()
        self.component_layer = ComponentLayerRenderer(self.stroke_system, category=category, style=style)
        self.category = category
        self.style = style

    def draw_character(self, svg, x, y, size, item ):

        g = SubElement(svg, "g", transform=f"translate({x},{y})")

        SubElement(
            g, "rect",
            x="0", y="0",
            width=str(size),
            height=str(size),
            fill="none",
            stroke="#ccc"
        )

        hint = item.get("hint", {})
        structure = item.get("Structure", {})
        connections = structure.get("connections", {})

        base_kwargs = {
            "motion": hint.get("motion", "flowing"),
            "pressure_curve": hint.get("pressure", "medium"),
            "gesture": hint.get("gesture", "press-lift"),
            "emphasis": hint.get("emphasis", "central"),
            "ink": hint.get("ink", {"wetness": 0.8, "feibai": 0.1}),
        }

        # 🧩 DELEGATE EVERYTHING
        components = self.component_layer.build_components(item, hint)

        self.component_layer.render(
            g,
            components,
            base_kwargs,
            connections,
            size 
        )