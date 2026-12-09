# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

from layer3_implementation.real_calligraphy.stroke import Stroke


class ComponentLayerRenderer:

    def __init__(self, stroke_system, category="kaishu", style="wangxizhi"):
        self.stroke_system = stroke_system
        self.category = category
        self.style = style

    def build_components(self, item, hint):

        composition = item.get("composition")

        raw_components = (
            composition.get("components", [])
            if composition
            else []
        )

        if not raw_components:
            raw_components = [{
                "name": "root",
                "stroke_ids": list(range(len(item.get("strokes", [])))),
                "region": {
                    "x": 0,
                    "y": 0,
                    "w": 1,
                    "h": 1
                }
            }]

        built_components = []

        for c in raw_components:

            stroke_objects = [
                Stroke(item["strokes"][i], char_hint=hint)
                for i in c.get("stroke_ids", [])
            ]

            built_components.append({
                "name": c.get("name", ""),
                "region": c.get("region", {}),
                "strokes": stroke_objects
            })

        return built_components

    def render(self, svg_group, components, base_kwargs, connections, size):

        for comp in components:

            region = comp["region"]

            for stroke in comp["strokes"]:
                print(f"Rendering stroke {stroke }")
                stroke_kwargs = {
                    **base_kwargs,

                    "stroke_width": stroke.raw.get("stroke_width", 2.0),

                    "width_variation": stroke.width_variation or {
                        "start": 2, "peak": 2.4, "end": 0.8
                    },

                    "gesture": stroke.gesture or base_kwargs["gesture"],
                    "pressure_curve": stroke.pressure_curve or base_kwargs["pressure_curve"],
                    "ink": stroke.ink or base_kwargs["ink"],

                    # layout info
                    "region": region,
                    "component_name": comp["name"]
                }

                self.stroke_system.render_stroke(
                    svg_group,
                    stroke,
                    connections,
                    size,
                    **stroke_kwargs
                )