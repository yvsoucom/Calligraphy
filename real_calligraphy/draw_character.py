from config import *
 
from real_calligraphy.draw_strokes import draw_strokes
from xml.etree.ElementTree import Element, SubElement, ElementTree
 

class draw_character:


    def draw_stroke(
        self,    
        svg_group,
        stroke,
        connections,
        size,
        stroke_width=None,
        motion=None,
        pressure_curve=None,
        width_variation=None,
        gesture=None,
        emphasis=None,
        ink=None
    ):
        """
        Draw a single stroke in SVG using type-specific functions.
        All hints and parameters are taken from JSON if provided.

        Parameters include ink for brush wetness and feibai effects.
        """
        t = stroke.get("stroke_type", "")

        # --- Extract stroke parameters ---
        stroke_width_base = stroke_width or stroke.get("stroke_width", 2.0)

        if width_variation:
            if isinstance(width_variation, dict):
                width_variation_tuple = (
                    width_variation.get("start", stroke_width_base),
                    width_variation.get("peak", stroke_width_base),
                    width_variation.get("end", stroke_width_base)
                )
            else:
                width_variation_tuple = tuple(width_variation)
        else:
            wv = stroke.get("width_variation", {"start": stroke_width_base, "peak": stroke_width_base, "end": stroke_width_base})
            width_variation_tuple = (
                wv.get("start", stroke_width_base),
                wv.get("peak", stroke_width_base),
                wv.get("end", stroke_width_base)
            )

        pressure_curve = pressure_curve or stroke.get("pressure_curve", {"start": 0.6, "peak": 0.8, "end": 0.3})
        motion = motion or stroke.get("motion", "flowing")
        gesture = gesture or stroke.get("gesture_trajectory", "press-lift")
        emphasis = emphasis or stroke.get("emphasis", "central")
        ink = ink or stroke.get("ink", {"wetness": 0.8, "feibai": 0.1})

        kwargs = {
            "motion": motion,
            "pressure_curve": pressure_curve,
            "width_variation": width_variation_tuple,
            "gesture": gesture,
            "emphasis": emphasis,
            "stroke_width": width_variation_tuple[1],
            "ink": ink,  # pass ink down
        }

        
        # -----------------------------
        # Dispatch to stroke type
        # -----------------------------
        strokes_renderer = draw_strokes()
        if t == "dian":
            strokes_renderer.draw_dian(svg_group, stroke, connections, size, **kwargs)
        elif t in ("longdian", "ldian"):
            strokes_renderer.draw_longdian(svg_group, stroke, connections, size, **kwargs)
        elif t == "heng":
            strokes_renderer.draw_heng(svg_group, stroke, connections, size, **kwargs)
        elif t in ("shu", "zhe"):
            strokes_renderer.draw_shu(svg_group, stroke, connections, size, **kwargs)
        elif t == "pie":
            strokes_renderer.draw_pie(svg_group, stroke, connections, size, **kwargs)
        elif t == "na":
            strokes_renderer.draw_na(svg_group, stroke, connections, size, **kwargs)
        elif t in ("heng-shu", "heng-zhe"):
            strokes_renderer.draw_heng_shu(svg_group, stroke, connections, size, **kwargs)
        elif t in ("heng-shu-gou", "heng-zhe-gou"):
            strokes_renderer.draw_heng_shu_gou(svg_group, stroke, connections, size, **kwargs)
        elif t == "heng-pie":
            strokes_renderer.draw_heng_pie(svg_group, stroke, connections, size, **kwargs)
        elif t in ("heng-shu-heng-gou", "heng-zhe-heng-gou"):
            strokes_renderer.draw_heng_shu_heng_gou(svg_group, stroke, connections, size, **kwargs)
        else:
            print(f"⚠ Warning: unknown stroke type '{t}' in stroke index {stroke.get('index')}")  

    from xml.etree.ElementTree import SubElement

    def draw_character(self,svg, x, y, size, item):
        """
        Draw a character in SVG at (x, y) with given size.
        Uses strokes and optionally the 'hint' details for style.
        """
        g = SubElement(svg, "g", transform=f"translate({x},{y})")

        # Optional character bounding box for debugging
        SubElement(
            g,
            "rect",
            x="0",
            y="0",
            width=str(size),
            height=str(size),
            fill="none",
            stroke="#ccc"
        )

        structure = item.get("Structure", {})
        connections = structure.get("connections", {})

        # Extract hints
        hint = structure.get("hint", {})
        motion = hint.get("motion", "flowing")
        pressure = hint.get("pressure", "medium")
        gesture = hint.get("gesture", "press-lift")
        emphasis = hint.get("emphasis", "central")
        ink = hint.get("ink", {"wetness": 0.8, "feibai": 0.1})
    
        for stroke in item.get("strokes", []):
            # Merge stroke-level AI/auto hints if present
        
            width_variation = stroke.get("width_variation", {"start": 2, "peak": 2.4, "end": 0.8})
            stroke_gesture = stroke.get("gesture_trajectory", gesture)
            stroke_ink = stroke.get("ink", ink)  # <-- use character hint if stroke doesn't define

            stroke_width = stroke.get("stroke_width", 2.0)
            stroke_pressure = stroke.get("pressure_curve", PRESSURE_MAP.get(pressure, PRESSURE_MAP["medium"]))
            # Pass all params to stroke drawing
            self.draw_stroke(
                g,
                stroke,
                connections,
                size,
                motion=motion,
                pressure_curve=stroke_pressure,
                width_variation=width_variation,
                gesture=stroke_gesture,
                emphasis=emphasis,
                stroke_width=stroke_width,
                ink=stroke_ink  # <-- pass ink here
            )
        

