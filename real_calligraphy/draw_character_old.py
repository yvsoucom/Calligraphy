from config import *
from xml.etree.ElementTree import SubElement

from real_calligraphy.stroke_render_system import StrokeRenderSystem
from real_calligraphy.stroke import Stroke 
 


class draw_character:

    def __init__(self):
        self.stroke_system = StrokeRenderSystem()

    def draw_character(self, svg, x, y, size, item):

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

        composition = item.get("composition", None)

        base_kwargs = {
            "motion": hint.get("motion", "flowing"),
            "pressure_curve": hint.get("pressure", "medium"),
            "gesture": hint.get("gesture", "press-lift"),
            "emphasis": hint.get("emphasis", "central"),
            "ink": hint.get("ink", {"wetness": 0.8, "feibai": 0.1}),
        }

        # ---------------------------------------------------
        # 🧩 1. FALLBACK (single component = whole character)
        # ---------------------------------------------------

        if not composition:
            composition = {
                "components": [{
                    "name": "root",
                    "stroke_ids": list(range(len(item.get("strokes", [])))),
                    "region": {"x": 0, "y": 0, "w": 1, "h": 1}
                }]
            }

        # ---------------------------------------------------
        # 🧩 2. BUILD COMPONENT LAYER (IMPORTANT CHANGE)
        # ---------------------------------------------------

        components = []

        for c in composition.get("components", []):

            stroke_objects = [
                Stroke(item["strokes"][i], char_hint=hint)
                for i in c.get("stroke_ids", [])
            ]

            components.append({
                "name": c.get("name", ""),
                "region": c.get("region", {}),
                "strokes": stroke_objects
            })

        # ---------------------------------------------------
        # 🧩 3. RENDER COMPONENTS → STROKES
        # ---------------------------------------------------

        for comp in components:

            region = comp["region"]
            stroke_objects = comp["strokes"]

            for stroke in stroke_objects:

                stroke_kwargs = {
                    **base_kwargs,

                    # stroke-level overrides
                    "stroke_width": stroke.raw.get("stroke_width", 2.0),

                    "width_variation": stroke.width_variation or {
                        "start": 2, "peak": 2.4, "end": 0.8
                    },

                    "gesture": stroke.gesture or base_kwargs["gesture"],
                    "pressure_curve": stroke.pressure_curve or base_kwargs["pressure_curve"],
                    "ink": stroke.ink or base_kwargs["ink"],

                    # 🧩 NEW: layout info (IMPORTANT)
                    "region": region,
                    "component_name": comp["name"]
                }

                self.stroke_system.render_stroke(
                    g,
                    stroke,
                    connections,
                    size,
                    **stroke_kwargs
                ) 